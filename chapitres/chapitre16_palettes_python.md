# 📘 Chapitre 16 : Générer des palettes avec Python (K-Means, clustering)

## Introduction

Python est l'outil idéal pour expérimenter avec les couleurs et créer des palettes personnalisées. Que ce soit pour extraire des palettes d'images existantes ou générer de nouvelles combinaisons, les algorithmes de clustering comme K-Means offrent des possibilités infinies.

Dans ce chapitre, nous explorerons les techniques pratiques de manipulation des couleurs en Python, du clustering à la génération créative de palettes.

---

## 16.1 Configuration de l'environnement

### 16.1.1 Installation des bibliothèques

**Bibliothèques essentielles :**
```bash
pip install numpy matplotlib pillow scikit-learn opencv-python
pip install colorama webcolors colour-science seaborn plotly
pip install librosa scipy skimage tensorflow  # Pour les applications avancées
```

**Environnement de développement :**
```python
# Imports standard pour la manipulation de couleurs
import numpy as np
import matplotlib.pyplot as plt
import cv2
from PIL import Image
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import colorsys
import webcolors
from colour import *
import seaborn as sns
from mpl_toolkits.mplot3d import Axes3D
```

### 16.1.2 Fonctions utilitaires de base

**Conversion d'espaces colorimétriques :**
```python
def rgb_to_hsv(rgb):
    """
    Convertit RGB vers HSV
    """
    rgb_normalized = np.array(rgb) / 255.0
    return colorsys.rgb_to_hsv(*rgb_normalized)

def rgb_to_lab(rgb):
    """
    Convertit RGB vers LAB
    """
    rgb_normalized = np.array(rgb) / 255.0

    # Matrice de transformation XYZ
    matrix = np.array([
        [0.4124, 0.3576, 0.1805],
        [0.2126, 0.7152, 0.0722],
        [0.0193, 0.1192, 0.9505]
    ])

    # Application gamma sRGB
    rgb_linear = np.where(rgb_normalized <= 0.04045,
                         rgb_normalized / 12.92,
                         ((rgb_normalized + 0.055) / 1.055) ** 2.4)

    # RGB → XYZ
    xyz = np.dot(rgb_linear, matrix.T)

    # Référence D65
    xyz_ref = np.array([0.95047, 1.0, 1.08883])
    xyz = xyz / xyz_ref

    # XYZ → LAB
    def f(t):
        return np.where(t > 0.008856, t ** (1/3), (7.787 * t) + (16/116))

    fx, fy, fz = f(xyz[0]), f(xyz[1]), f(xyz[2])

    L = 116 * fy - 16
    a = 500 * (fx - fy)
    b = 200 * (fy - fz)

    return np.array([L, a, b])

def hex_to_rgb(hex_color):
    """
    Convertit hex vers RGB
    """
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    """
    Convertit RGB vers hex
    """
    return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2]))
```

---

## 16.2 Extraction de palettes d'images

### 16.2.1 K-Means pour clustering colorimétrique

**Extraction basique :**
```python
def extract_palette_kmeans(image_path, n_colors=5, color_space='rgb'):
    """
    Extrait une palette de couleurs avec K-Means
    """
    # Chargement de l'image
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Reshape en liste de pixels
    pixels = image.reshape(-1, 3)

    # Conversion d'espace colorimétrique si nécessaire
    if color_space == 'lab':
        # Conversion RGB → LAB
        lab_pixels = []
        for pixel in pixels:
            lab = rgb_to_lab(pixel)
            lab_pixels.append(lab)
        pixels = np.array(lab_pixels)
    elif color_space == 'hsv':
        # Conversion RGB → HSV
        hsv_pixels = []
        for pixel in pixels:
            hsv = rgb_to_hsv(pixel)
            hsv_pixels.append([hsv[0]*360, hsv[1]*100, hsv[2]*100])
        pixels = np.array(hsv_pixels)

    # Clustering K-Means
    kmeans = KMeans(n_clusters=n_colors, random_state=42)
    labels = kmeans.fit_predict(pixels)
    centers = kmeans.cluster_centers_

    # Conversion retour RGB
    if color_space == 'lab':
        # LAB → RGB (approximation)
        centers_rgb = []
        for center in centers:
            # Conversion simplifiée LAB → RGB
            rgb = lab_to_rgb_approx(center)
            centers_rgb.append(rgb)
        centers = np.array(centers_rgb)
    elif color_space == 'hsv':
        # HSV → RGB
        centers_rgb = []
        for center in centers:
            rgb = colorsys.hsv_to_rgb(center[0]/360, center[1]/100, center[2]/100)
            centers_rgb.append([rgb[0]*255, rgb[1]*255, rgb[2]*255])
        centers = np.array(centers_rgb)

    # Tri par luminance pour présentation
    luminance_order = []
    for center in centers:
        luminance = 0.299*center[0] + 0.587*center[1] + 0.114*center[2]
        luminance_order.append(luminance)

    sorted_indices = np.argsort(luminance_order)[::-1]  # Du plus clair au plus foncé
    sorted_centers = centers[sorted_indices]

    return sorted_centers.astype(int)
```

### 16.2.2 Optimisation du nombre de clusters

**Méthode du coude :**
```python
def find_optimal_clusters_elbow(image_path, max_clusters=15, color_space='rgb'):
    """
    Trouve le nombre optimal de clusters avec la méthode du coude
    """
    # Chargement et préparation
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pixels = image.reshape(-1, 3)

    if color_space == 'lab':
        lab_pixels = [rgb_to_lab(pixel) for pixel in pixels]
        pixels = np.array(lab_pixels)

    # Calcul de l'inertie pour différents nombres de clusters
    inertias = []
    silhouette_scores = []

    for k in range(2, max_clusters + 1):
        kmeans = KMeans(n_clusters=k, random_state=42)
        labels = kmeans.fit_predict(pixels)
        inertias.append(kmeans.inertia_)

        if k > 2:  # Silhouette score nécessite au moins 2 clusters
            silhouette = silhouette_score(pixels, labels)
            silhouette_scores.append(silhouette)

    # Recherche du coude
    differences = np.diff(inertias)
    second_differences = np.diff(differences)
    optimal_k = np.argmax(second_differences) + 2  # +2 car diff enlève 2 éléments

    # Visualisation
    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.plot(range(2, max_clusters + 1), inertias, 'bo-')
    plt.axvline(x=optimal_k, color='r', linestyle='--')
    plt.xlabel('Nombre de clusters')
    plt.ylabel('Inertie')
    plt.title('Méthode du coude')

    plt.subplot(1, 2, 2)
    plt.plot(range(3, max_clusters + 1), silhouette_scores, 'go-')
    plt.xlabel('Nombre de clusters')
    plt.ylabel('Score de silhouette')
    plt.title('Score de silhouette')

    plt.tight_layout()
    plt.show()

    return optimal_k
```

### 16.2.3 Visualisation des palettes

**Affichage des palettes :**
```python
def display_palette(palette_colors, color_names=None, save_path=None):
    """
    Affiche une palette de couleurs avec leurs noms
    """
    n_colors = len(palette_colors)
    fig, axes = plt.subplots(1, n_colors, figsize=(2*n_colors, 2))

    for i, color in enumerate(palette_colors):
        # Création du patch de couleur
        axes[i].imshow([[color/255.0]], extent=[0, 1, 0, 1])

        # Ajout du nom de couleur si disponible
        if color_names and i < len(color_names):
            axes[i].text(0.5, 0.5, color_names[i],
                        ha='center', va='center', fontsize=10,
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

        # Code hex
        hex_color = rgb_to_hex(color)
        axes[i].text(0.5, 0.1, hex_color,
                    ha='center', va='center', fontsize=8,
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.8))

        axes[i].set_xlim(0, 1)
        axes[i].set_ylim(0, 1)
        axes[i].axis('off')

    plt.suptitle(f'Palette de {n_colors} couleurs', fontsize=14)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')

    plt.show()

    # Affichage des codes hex
    print("Codes hexadécimaux:")
    for i, color in enumerate(palette_colors):
        hex_color = rgb_to_hex(color)
        name = color_names[i] if color_names and i < len(color_names) else "Inconnu"
        print(f"{i+1}. {hex_color} - {name}")
```

---

## 16.3 Clustering avancé

### 16.3.1 Clustering spectral

**Segmentation par graphes :**
```python
from sklearn.cluster import SpectralClustering

def spectral_color_clustering(image_path, n_clusters=5):
    """
    Clustering spectral pour la segmentation couleur
    """
    # Chargement image
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pixels = image.reshape(-1, 3)

    # Conversion LAB pour distance perceptuelle
    lab_pixels = []
    for pixel in pixels:
        lab = rgb_to_lab(pixel)
        lab_pixels.append(lab)
    pixels_lab = np.array(lab_pixels)

    # Construction de la matrice de similarité
    from sklearn.metrics.pairwise import rbf_kernel
    gamma = 1.0 / (np.mean(np.var(pixels_lab, axis=0)))  # Gamma adaptatif
    similarity_matrix = rbf_kernel(pixels_lab, gamma=gamma)

    # Clustering spectral
    spectral = SpectralClustering(n_clusters=n_clusters,
                                affinity='precomputed',
                                random_state=42)
    labels = spectral.fit_predict(similarity_matrix)

    # Extraction des centroïdes
    centroids = []
    for i in range(n_clusters):
        mask = labels == i
        centroid = np.mean(pixels_lab[mask], axis=0)
        centroids.append(centroid)

    # Conversion RGB
    centroids_rgb = []
    for centroid in centroids:
        rgb = lab_to_rgb_approx(centroid)
        centroids_rgb.append(rgb)

    # Tri par luminance
    luminance_order = [0.299*c[0] + 0.587*c[1] + 0.114*c[2] for c in centroids_rgb]
    sorted_indices = np.argsort(luminance_order)[::-1]
    sorted_centroids = np.array(centroids_rgb)[sorted_indices]

    return sorted_centroids.astype(int)
```

### 16.3.2 DBSCAN pour couleurs

**Clustering basé densité :**
```python
from sklearn.cluster import DBSCAN

def dbscan_color_clustering(image_path, eps=10, min_samples=100):
    """
    Clustering DBSCAN pour les couleurs
    """
    # Chargement image
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pixels = image.reshape(-1, 3)

    # Conversion LAB
    lab_pixels = []
    for pixel in pixels:
        lab = rgb_to_lab(pixel)
        lab_pixels.append(lab)
    pixels_lab = np.array(lab_pixels)

    # DBSCAN
    dbscan = DBSCAN(eps=eps, min_samples=min_samples, metric='euclidean')
    labels = dbscan.fit_predict(pixels_lab)

    # Nombre de clusters (excluant le bruit -1)
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)

    # Extraction des centroïdes
    centroids = []
    for i in range(n_clusters):
        mask = labels == i
        centroid = np.mean(pixels_lab[mask], axis=0)
        centroids.append(centroid)

    # Conversion RGB et tri
    centroids_rgb = []
    for centroid in centroids:
        rgb = lab_to_rgb_approx(centroid)
        centroids_rgb.append(rgb)

    luminance_order = [0.299*c[0] + 0.587*c[1] + 0.114*c[2] for c in centroids_rgb]
    sorted_indices = np.argsort(luminance_order)[::-1]
    sorted_centroids = np.array(centroids_rgb)[sorted_indices]

    return sorted_centroids.astype(int), n_clusters
```

### 16.3.3 Clustering hiérarchique

**Dendrogramme et analyse :**
```python
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster

def hierarchical_color_clustering(image_path, n_clusters=5, method='ward'):
    """
    Clustering hiérarchique pour les couleurs
    """
    # Chargement image
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    pixels = image.reshape(-1, 3)

    # Conversion LAB
    lab_pixels = []
    for pixel in pixels:
        lab = rgb_to_lab(pixel)
        lab_pixels.append(lab)
    pixels_lab = np.array(lab_pixels)

    # Clustering hiérarchique
    linkage_matrix = linkage(pixels_lab, method=method)

    # Extraction des clusters
    labels = fcluster(linkage_matrix, n_clusters, criterion='maxclust')

    # Extraction des centroïdes
    centroids = []
    for i in range(1, n_clusters + 1):
        mask = labels == i
        centroid = np.mean(pixels_lab[mask], axis=0)
        centroids.append(centroid)

    # Conversion RGB
    centroids_rgb = []
    for centroid in centroids:
        rgb = lab_to_rgb_approx(centroid)
        centroids_rgb.append(rgb)

    # Tri par luminance
    luminance_order = [0.299*c[0] + 0.587*c[1] + 0.114*c[2] for c in centroids_rgb]
    sorted_indices = np.argsort(luminance_order)[::-1]
    sorted_centroids = np.array(centroids_rgb)[sorted_indices]

    # Visualisation du dendrogramme
    plt.figure(figsize=(10, 6))
    dendrogram(linkage_matrix, truncate_mode='lastp', p=20, show_leaf_counts=True)
    plt.title('Dendrogramme du clustering hiérarchique')
    plt.xlabel('Pixels')
    plt.ylabel('Distance')
    plt.show()

    return sorted_centroids.astype(int)
```

---

## 16.4 Génération de palettes créatives

### 16.4.1 Palettes harmoniques

**Harmonies colorimétriques :**
```python
def generate_harmonious_palette(base_color, harmony_type='complementary', n_colors=5):
    """
    Génère une palette harmonieuse basée sur une couleur de base
    """
    # Conversion RGB → HSV
    base_hsv = rgb_to_hsv(base_color)

    # Génération selon le type d'harmonie
    if harmony_type == 'complementary':
        # Couleurs complémentaires
        hues = [(base_hsv[0] + i * 180) % 360 for i in range(n_colors)]

    elif harmony_type == 'triadic':
        # Harmonie triadique
        hues = [(base_hsv[0] + i * 120) % 360 for i in range(n_colors)]

    elif harmony_type == 'analogous':
        # Harmonie analogue
        hues = [(base_hsv[0] + i * 30) % 360 for i in range(-2, n_colors-2)]

    elif harmony_type == 'tetradic':
        # Harmonie tétradique
        hues = [(base_hsv[0] + i * 90) % 360 for i in range(n_colors)]

    elif harmony_type == 'split_complementary':
        # Harmonie complémentaire partagée
        hues = [base_hsv[0], (base_hsv[0] + 150) % 360, (base_hsv[0] + 210) % 360]
        if n_colors > 3:
            # Ajout de variations
            hues.extend([(base_hsv[0] + i * 30) % 360 for i in range(n_colors-3)])

    # Génération des couleurs avec variations de saturation et luminance
    palette = []
    for i, hue in enumerate(hues[:n_colors]):
        # Variation de saturation
        saturation = base_hsv[1] * (0.6 + 0.4 * (i % 3) / 2)

        # Variation de luminance
        if harmony_type == 'monochromatic':
            luminance = base_hsv[2] * (0.3 + 0.7 * i / (n_colors-1))
        else:
            luminance = base_hsv[2] * (0.4 + 0.6 * ((i % 2) + (i // 2) * 0.2))

        # Conversion RGB
        rgb = colorsys.hsv_to_rgb(hue/360, saturation, luminance)
        palette.append([int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255)])

    return np.array(palette)
```

### 16.4.2 Palettes basées sur des concepts

**Palettes sémantiques :**
```python
def generate_semantic_palette(concept, mood='neutral', n_colors=5):
    """
    Génère une palette basée sur un concept sémantique
    """
    # Mappings concept → couleurs
    concept_color_mapping = {
        'nature': {
            'base_colors': [[34, 139, 34], [0, 128, 0], [107, 142, 35]],  # Vert
            'harmony': 'analogous',
            'saturation': 0.7,
            'luminance': 0.6
        },
        'ocean': {
            'base_colors': [[0, 105, 148], [70, 130, 180], [100, 149, 237]],  # Bleu
            'harmony': 'analogous',
            'saturation': 0.8,
            'luminance': 0.5
        },
        'sunset': {
            'base_colors': [[255, 69, 0], [255, 140, 0], [255, 215, 0]],  # Orange/Jaune
            'harmony': 'analogous',
            'saturation': 0.9,
            'luminance': 0.7
        },
        'vintage': {
            'base_colors': [[139, 69, 19], [160, 82, 45], [205, 133, 63]],  # Brun
            'harmony': 'monochromatic',
            'saturation': 0.4,
            'luminance': 0.5
        },
        'neon': {
            'base_colors': [[255, 0, 128], [0, 255, 255], [255, 255, 0]],  # Fluo
            'harmony': 'triadic',
            'saturation': 1.0,
            'luminance': 0.8
        }
    }

    if concept in concept_color_mapping:
        config = concept_color_mapping[concept]

        # Génération de base
        base_palette = generate_harmonious_palette(
            config['base_colors'][0],
            config['harmony'],
            n_colors
        )

        # Ajustements selon le mood
        mood_adjustments = {
            'happy': {'saturation': 1.2, 'luminance': 1.1},
            'calm': {'saturation': 0.7, 'luminance': 0.9},
            'energetic': {'saturation': 1.3, 'luminance': 1.0},
            'melancholic': {'saturation': 0.5, 'luminance': 0.7}
        }

        if mood in mood_adjustments:
            adjustments = mood_adjustments[mood]

            # Application des ajustements
            adjusted_palette = []
            for color in base_palette:
                hsv = rgb_to_hsv(color)

                # Ajustement saturation
                new_saturation = min(1.0, hsv[1] * adjustments['saturation'])

                # Ajustement luminance
                new_luminance = min(1.0, hsv[2] * adjustments['luminance'])

                # Conversion retour RGB
                rgb = colorsys.hsv_to_rgb(hsv[0], new_saturation, new_luminance)
                adjusted_palette.append([int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255)])

            return np.array(adjusted_palette)

    # Fallback : palette harmonieuse aléatoire
    return generate_harmonious_palette(
        [np.random.randint(0, 255) for _ in range(3)],
        'triadic',
        n_colors
    )
```

---

## 16.5 Analyse et évaluation

### 16.5.1 Métriques de qualité

**Évaluation de palette :**
```python
def evaluate_palette_quality(palette, reference_image=None):
    """
    Évalue la qualité d'une palette
    """
    evaluation = {}

    # Conversion LAB pour évaluation perceptuelle
    palette_lab = []
    for color in palette:
        lab = rgb_to_lab(color)
        palette_lab.append(lab)
    palette_lab = np.array(palette_lab)

    # Contraste global
    luminance_values = palette_lab[:, 0]
    evaluation['contrast'] = np.std(luminance_values) / np.mean(luminance_values)

    # Balance chromatique
    a_values = palette_lab[:, 1]
    b_values = palette_lab[:, 2]
    evaluation['chromatic_balance'] = np.sqrt(np.std(a_values)**2 + np.std(b_values)**2)

    # Diversité colorimétrique
    color_distances = []
    for i in range(len(palette_lab)):
        for j in range(i+1, len(palette_lab)):
            distance = np.linalg.norm(palette_lab[i] - palette_lab[j])
            color_distances.append(distance)
    evaluation['diversity'] = np.mean(color_distances)

    # Harmonie ΔE2000
    delta_e_values = []
    for i in range(len(palette_lab)):
        for j in range(i+1, len(palette_lab)):
            delta_e = delta_e_2000(palette_lab[i], palette_lab[j])
            delta_e_values.append(delta_e)
    evaluation['mean_delta_e'] = np.mean(delta_e_values)

    # Si image de référence disponible
    if reference_image is not None:
        reference_palette = extract_palette_kmeans(reference_image, len(palette))
        reference_lab = np.array([rgb_to_lab(color) for color in reference_palette])

        # Similarité avec la référence
        similarity_scores = []
        for color in palette_lab:
            distances = [np.linalg.norm(color - ref_color) for ref_color in reference_lab]
            similarity_scores.append(min(distances))
        evaluation['reference_similarity'] = 1 / (1 + np.mean(similarity_scores))

    return evaluation
```

### 16.5.2 Visualisation avancée

**Représentation 3D des palettes :**
```python
def visualize_palette_3d(palette, space='lab'):
    """
    Visualise une palette dans l'espace colorimétrique 3D
    """
    fig = plt.figure(figsize=(12, 8))

    if space == 'lab':
        # Conversion LAB
        colors_3d = []
        for color in palette:
            lab = rgb_to_lab(color)
            colors_3d.append(lab)
        colors_3d = np.array(colors_3d)

        ax = fig.add_subplot(111, projection='3d')
        ax.scatter(colors_3d[:, 1], colors_3d[:, 2], colors_3d[:, 0],
                  c=[color/255 for color in palette], s=200, alpha=0.8)

        ax.set_xlabel('a* (rouge-vert)')
        ax.set_ylabel('b* (jaune-bleu)')
        ax.set_zlabel('L* (luminance)')

    elif space == 'hsv':
        # Conversion HSV
        colors_3d = []
        for color in palette:
            hsv = rgb_to_hsv(color)
            colors_3d.append([hsv[0]*360, hsv[1]*100, hsv[2]*100])
        colors_3d = np.array(colors_3d)

        ax = fig.add_subplot(111, projection='3d')
        ax.scatter(colors_3d[:, 0], colors_3d[:, 1], colors_3d[:, 2],
                  c=[color/255 for color in palette], s=200, alpha=0.8)

        ax.set_xlabel('Teinte (H)')
        ax.set_ylabel('Saturation (S)')
        ax.set_zlabel('Valeur (V)')

    # Ajout des étiquettes
    for i, color in enumerate(palette):
        if space == 'lab':
            lab = rgb_to_lab(color)
            label = f'#{rgb_to_hex(color)}\nL:{lab[0]:.0f}'
        else:
            hsv = rgb_to_hsv(color)
            label = f'#{rgb_to_hex(color)}\nH:{hsv[0]*360:.0f}°'

        ax.text(colors_3d[i, 0], colors_3d[i, 1], colors_3d[i, 2], label, fontsize=8)

    plt.title(f'Palette dans l\'espace {space.upper()}')
    plt.show()
```

---

## 16.6 Applications pratiques

### 16.6.1 Génération de palettes pour le web

**Palette CSS complète :**
```python
def generate_css_palette(palette, palette_name="my_palette"):
    """
    Génère une palette CSS complète
    """
    css_variables = []
    css_variables.append(f"/* Palette {palette_name} */")
    css_variables.append(":root {")

    # Couleurs primaires
    for i, color in enumerate(palette):
        hex_color = rgb_to_hex(color)
        css_variables.append(f"  --color-primary-{i+1}: {hex_color};")

    # Variations de luminance
    for i, color in enumerate(palette):
        hex_color = rgb_to_hex(color)

        # Version plus claire
        lighter = adjust_luminance(color, 1.3)
        hex_lighter = rgb_to_hex(lighter)
        css_variables.append(f"  --color-primary-{i+1}-light: {hex_lighter};")

        # Version plus foncée
        darker = adjust_luminance(color, 0.7)
        hex_darker = rgb_to_hex(darker)
        css_variables.append(f"  --color-primary-{i+1}-dark: {hex_darker};")

    css_variables.append("}")

    # Classes utilitaires
    utility_classes = []
    for i in range(len(palette)):
        utility_classes.append(f".bg-primary-{i+1} {{ background-color: var(--color-primary-{i+1}); }}")
        utility_classes.append(f".text-primary-{i+1} {{ color: var(--color-primary-{i+1}); }}")

    return "\n".join(css_variables), "\n".join(utility_classes)
```

### 16.6.2 Analyse d'images de marque

**Extraction de brand colors :**
```python
def extract_brand_colors(image_path, brand_name=""):
    """
    Extrait les couleurs de marque d'une image
    """
    # Extraction avec différents algorithmes
    kmeans_palette = extract_palette_kmeans(image_path, n_colors=5, color_space='lab')
    spectral_palette = spectral_color_clustering(image_path, n_clusters=5)
    dbscan_palette, n_clusters = dbscan_color_clustering(image_path, eps=15, min_samples=50)

    # Fusion des résultats
    all_colors = []
    for palette in [kmeans_palette, spectral_palette, dbscan_palette]:
        for color in palette:
            all_colors.append(color)

    # Suppression des doublons
    unique_colors = remove_similar_colors(all_colors, threshold=20)

    # Recherche de noms de couleurs
    color_names = []
    for color in unique_colors:
        try:
            name = webcolors.rgb_to_name(tuple(color))
        except ValueError:
            # Recherche du nom le plus proche
            name = find_closest_color_name(color)
        color_names.append(name)

    # Rapport
    brand_report = {
        'brand_name': brand_name,
        'extracted_colors': unique_colors,
        'color_names': color_names,
        'dominant_color': unique_colors[0],
        'complementary_colors': find_complementary_colors(unique_colors[0]),
        'color_temperature': classify_temperature(unique_colors[0])
    }

    return brand_report
```

### 16.6.3 Génération de motifs

**Motifs basés sur les palettes :**
```python
def generate_pattern_from_palette(palette, pattern_type='stripes'):
    """
    Génère un motif basé sur une palette
    """
    # Dimensions du motif
    width, height = 200, 200
    pattern = np.zeros((height, width, 3), dtype=np.uint8)

    if pattern_type == 'stripes':
        # Rayures
        stripe_width = width // len(palette)
        for i, color in enumerate(palette):
            start_x = i * stripe_width
            end_x = (i + 1) * stripe_width
            pattern[:, start_x:end_x] = color

    elif pattern_type == 'checkerboard':
        # Damier
        square_size = 20
        for i in range(len(palette)):
            for y in range(0, height, square_size):
                for x in range(0, width, square_size):
                    if (x // square_size + y // square_size) % len(palette) == i:
                        pattern[y:y+square_size, x:x+square_size] = palette[i]

    elif pattern_type == 'gradient':
        # Dégradé
        for y in range(height):
            for x in range(width):
                # Interpolation entre couleurs
                t = (x + y) / (width + height)
                color_idx = int(t * (len(palette) - 1))
                alpha = (t * (len(palette) - 1)) - color_idx

                color1 = palette[color_idx]
                color2 = palette[(color_idx + 1) % len(palette)]

                # Interpolation linéaire
                interpolated = color1 * (1 - alpha) + color2 * alpha
                pattern[y, x] = interpolated.astype(int)

    # Sauvegarde
    pattern_image = Image.fromarray(pattern, 'RGB')
    pattern_image.save(f'pattern_{pattern_type}.png')

    return pattern
```

---

## 16.7 Synthèse du chapitre

### Points clés à retenir

1. **Clustering** : K-Means, spectral, DBSCAN, hiérarchique
2. **Extraction** : méthodes perceptuelles (LAB) vs techniques (RGB)
3. **Génération** : harmonies traditionnelles et créatives
4. **Évaluation** : métriques de qualité et harmonie
5. **Applications** : web, branding, art génératif

### Exercice pratique

1. Extrayez la palette d'une image avec K-Means
2. Comparez les résultats avec différents espaces colorimétriques
3. Générez une palette harmonieuse basée sur une couleur
4. Créez un motif avec votre palette

### Questions de réflexion

- Comment optimiser les algorithmes de clustering pour les couleurs ?
- Quelles métriques sont les plus importantes pour évaluer une palette ?
- Comment adapter les méthodes aux différents contextes culturels ?

### Prochain chapitre

Maintenant que nous maîtrisons la programmation des palettes, explorons **la reconnaissance et correction automatique des couleurs**.

---

## 📚 Références et lectures complémentaires

- **scikit-learn documentation** pour les algorithmes de clustering
- **OpenCV tutorials** pour le traitement d'image
- **Color Science** pour les espaces colorimétriques
- **Python Data Science Handbook** de Jake VanderPlas

---

*« Le code transforme les couleurs en possibilités infinies. »* - Philosophie de la programmation
