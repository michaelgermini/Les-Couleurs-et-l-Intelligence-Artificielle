# 📘 Chapitre 8 : Colorimétrie computationnelle et clustering chromatique

## Introduction

La colorimétrie computationnelle combine mathématiques, statistiques et informatique pour analyser, mesurer et manipuler les couleurs de manière quantitative. Le clustering chromatique, quant à lui, regroupe les couleurs similaires pour extraire des palettes et des motifs.

Dans ce chapitre, nous explorerons les méthodes algorithmiques pour comprendre et organiser l'information colorimétrique.

---

## 8.1 Colorimétrie : Mesure et quantification

### 8.1.1 Espace colorimétrique CIE

**CIE 1931 XYZ :**
- Fondement de tous les espaces colorimétriques modernes
- Basé sur des fonctions de matching colorimétrique
- Observateur standard 2° (CIE 1931) et 10° (CIE 1964)

```python
# Fonctions de matching CIE 1931
def cie_matching_functions(wavelength):
    """
    Retourne les fonctions de matching pour une longueur d'onde
    """
    # Interpolation des valeurs tabulées
    x_bar = interpolate(wavelength, cie_x_data)
    y_bar = interpolate(wavelength, cie_y_data)
    z_bar = interpolate(wavelength, cie_z_data)

    return x_bar, y_bar, z_bar

# Conversion RGB → XYZ
def rgb_to_xyz(rgb):
    """
    Conversion RGB vers XYZ selon CIE 1931
    """
    # Matrice de transformation (sRGB → XYZ)
    matrix = np.array([
        [0.4124, 0.3576, 0.1805],
        [0.2126, 0.7152, 0.0722],
        [0.0193, 0.1192, 0.9505]
    ])

    # Application gamma sRGB
    rgb_linear = np.where(rgb <= 0.04045,
                         rgb / 12.92,
                         ((rgb + 0.055) / 1.055) ** 2.4)

    return np.dot(rgb_linear, matrix.T)
```

**Diagramme de chromaticité :**
```python
def plot_chromaticity_diagram():
    """
    Trace le diagramme de chromaticité CIE 1931
    """
    wavelengths = np.arange(380, 781, 5)

    # Calcul des coordonnées chromatiques
    x, y = [], []
    for wl in wavelengths:
        X, Y, Z = cie_matching_functions(wl)
        total = X + Y + Z
        if total > 0:
            x.append(X / total)
            y.append(Y / total)

    plt.figure(figsize=(8, 8))
    plt.plot(x, y, 'r-', linewidth=2)
    plt.plot([0.333, 0.333], [0, 1], 'k--', alpha=0.5)  # Ligne des pourpres

    # Triangle sRGB
    rgb_triangle = np.array([[1,0], [0,1], [0,0]])
    plt.plot(rgb_triangle[:,0], rgb_triangle[:,1], 'b-', linewidth=2)

    plt.xlabel('x')
    plt.ylabel('y')
    plt.title('Diagramme de chromaticité CIE 1931')
    plt.grid(True, alpha=0.3)
    plt.axis('equal')
```

### 8.1.2 Différences colorimétriques

**Delta E 76 (CIE 1976) :**
```python
def delta_e_76(lab1, lab2):
    """
    Calcule la différence colorimétrique ΔE*76
    """
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    delta_L = L1 - L2
    delta_a = a1 - a2
    delta_b = b1 - b2

    return np.sqrt(delta_L**2 + delta_a**2 + delta_b**2)
```

**Delta E 2000 (CIEDE2000) :**
```python
def delta_e_2000(lab1, lab2):
    """
    Calcule la différence colorimétrique ΔE*00 (perceptuellement uniforme)
    """
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    # Calculs selon la formule CIEDE2000
    # (Facteurs de correction pour différentes conditions)

    # Composante de luminance
    L_bar = (L1 + L2) / 2
    C1 = np.sqrt(a1**2 + b1**2)
    C2 = np.sqrt(a2**2 + b2**2)
    C_bar = (C1 + C2) / 2

    # Composante de teinte
    a1_prime = a1 + (a1 / 2) * (1 - np.sqrt(C_bar**7 / (C_bar**7 + 25**7)))
    a2_prime = a2 + (a2 / 2) * (1 - np.sqrt(C_bar**7 / (C_bar**7 + 25**7)))

    C1_prime = np.sqrt(a1_prime**2 + b1**2)
    C2_prime = np.sqrt(a2_prime**2 + b2**2)
    C_bar_prime = (C1_prime + C2_prime) / 2
    delta_C_prime = C2_prime - C1_prime

    h1_prime = np.degrees(np.arctan2(b1, a1_prime)) % 360
    h2_prime = np.degrees(np.arctan2(b2, a2_prime)) % 360

    delta_h_prime = h2_prime - h1_prime
    if abs(delta_h_prime) > 180:
        delta_h_prime -= 360 * np.sign(delta_h_prime)

    delta_H_prime = 2 * np.sqrt(C1_prime * C2_prime) * np.sin(np.radians(delta_h_prime) / 2)

    # Facteurs de pondération
    RT = (2 * np.sqrt(C_bar_prime**7 / (C_bar_prime**7 + 25**7))) * \
         np.sin(np.radians(60 * np.exp(-((np.degrees(np.arctan2(b2, a2)) - 275) / 25)**2)))

    L_prime = (L1 + L2) / 2
    T = (1 - 0.17 * np.cos(np.radians(L_prime - 50)) + 0.24 * np.cos(np.radians(2 * L_prime)) +
         0.32 * np.cos(np.radians(3 * L_prime + 6)) - 0.20 * np.cos(np.radians(4 * L_prime - 63)))

    SL = 1 + (0.015 * (L_prime - 50)**2) / np.sqrt(20 + (L_prime - 50)**2)
    SC = 1 + 0.045 * C_bar_prime
    SH = 1 + 0.015 * C_bar_prime * T
    RT = (-2 * np.sqrt(C_bar_prime**7 / (C_bar_prime**7 + 25**7)) *
          np.sin(np.radians(60 * np.exp(-((np.degrees(np.arctan2(b2, a2)) - 275) / 25)**2))))

    delta_theta = 30 * np.exp(-((np.degrees(np.arctan2(b2, a2)) - 275) / 25)**2)
    RC = 2 * np.sqrt(C_bar_prime**7 / (C_bar_prime**7 + 25**7))
    delta_L_prime = L2 - L1
    delta_C_prime = C2_prime - C1_prime

    # Calcul final ΔE2000
    term1 = delta_L_prime / (kL * SL)
    term2 = delta_C_prime / (kC * SC)
    term3 = delta_H_prime / (kH * SH)

    return np.sqrt(term1**2 + term2**2 + term3**2 + RT * term2 * term3)
```

**Interprétation des ΔE :**
- ΔE < 1 : Différence imperceptible
- 1 < ΔE < 2 : Différence à peine perceptible
- 2 < ΔE < 3.5 : Différence acceptable
- ΔE > 3.5 : Différence inacceptable

---

## 8.2 Clustering chromatique : Algorithmes et méthodes

### 8.2.1 K-Means pour les couleurs

**Principe :**
```python
from sklearn.cluster import KMeans

def kmeans_color_clustering(image, n_clusters=8):
    """
    Clustering K-Means des couleurs d'une image
    """
    # Reshape en liste de pixels
    pixels = image.reshape(-1, 3)

    # Clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    labels = kmeans.fit_predict(pixels)

    # Centroides (couleurs principales)
    centroids = kmeans.cluster_centers_.astype(int)

    # Reconstruction avec couleurs quantifiées
    quantized = centroids[labels].reshape(image.shape)

    return quantized, centroids, labels
```

**Optimisation du nombre de clusters :**
```python
def elbow_method(image, max_clusters=15):
    """
    Méthode du coude pour déterminer le nombre optimal de clusters
    """
    pixels = image.reshape(-1, 3)

    inertias = []
    for k in range(1, max_clusters + 1):
        kmeans = KMeans(n_clusters=k, random_state=42)
        kmeans.fit(pixels)
        inertias.append(kmeans.inertia_)

    # Graphique de la méthode du coude
    plt.figure(figsize=(10, 6))
    plt.plot(range(1, max_clusters + 1), inertias, 'bo-')
    plt.xlabel('Nombre de clusters')
    plt.ylabel('Inertie')
    plt.title('Méthode du coude pour K-Means')
    plt.grid(True, alpha=0.3)

    # Recherche du coude
    differences = np.diff(inertias)
    second_diff = np.diff(differences)
    optimal_k = np.argmax(second_diff) + 2  # +2 car diff enlève 2 éléments

    return optimal_k
```

### 8.2.2 Clustering spectral

**Segmentation par graphes :**
```python
from sklearn.cluster import SpectralClustering

def spectral_color_clustering(image, n_clusters=5):
    """
    Clustering spectral pour la segmentation couleur
    """
    # Construction du graphe de similarité
    pixels = image.reshape(-1, 3)

    # Matrice de similarité (distance euclidienne dans LAB)
    from sklearn.metrics.pairwise import rbf_kernel
    similarity_matrix = rbf_kernel(pixels, gamma=0.1)

    # Clustering spectral
    spectral = SpectralClustering(n_clusters=n_clusters,
                                affinity='precomputed',
                                random_state=42)
    labels = spectral.fit_predict(similarity_matrix)

    # Reconstruction
    centroids = []
    for i in range(n_clusters):
        mask = labels == i
        centroid = np.mean(pixels[mask], axis=0)
        centroids.append(centroid)

    return labels.reshape(image.shape[:2]), centroids
```

### 8.2.3 DBSCAN pour couleurs

**Clustering basé densité :**
```python
from sklearn.cluster import DBSCAN

def dbscan_color_clustering(image, eps=10, min_samples=100):
    """
    Clustering DBSCAN pour les couleurs
    """
    # Conversion en LAB pour distance perceptuelle
    lab_image = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    pixels_lab = lab_image.reshape(-1, 3)

    # DBSCAN avec distance euclidienne dans LAB
    dbscan = DBSCAN(eps=eps, min_samples=min_samples, metric='euclidean')
    labels = dbscan.fit_predict(pixels_lab)

    # Nombre de clusters trouvés
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)

    # Centroids des clusters (excluant le bruit -1)
    centroids = []
    for i in range(n_clusters):
        mask = labels == i
        centroid = np.mean(pixels_lab[mask], axis=0)
        centroids.append(centroid)

    return labels.reshape(lab_image.shape[:2]), centroids, n_clusters
```

---

## 8.3 Extraction de palettes

### 8.3.1 Méthodes traditionnelles

**Histogramme avec pics :**
```python
def extract_palette_histogram(image, n_colors=5):
    """
    Extraction de palette basée sur l'histogramme
    """
    # Histogramme 3D
    hist = cv2.calcHist([image], [0,1,2], None, [32,32,32], [0,256,0,256,0,256])

    # Recherche des pics
    from scipy.signal import find_peaks
    flat_hist = hist.flatten()
    peaks, _ = find_peaks(flat_hist, height=np.max(flat_hist)*0.1)

    # Conversion indices vers couleurs
    palette = []
    for peak_idx in peaks[:n_colors]:
        r = (peak_idx // (32*32)) * (256//32)
        g = ((peak_idx // 32) % 32) * (256//32)
        b = (peak_idx % 32) * (256//32)
        palette.append([r, g, b])

    return np.array(palette)
```

### 8.3.2 Méthodes perceptuelles

**LAB avec tri perceptuel :**
```python
def perceptual_palette_sorting(palette_rgb):
    """
    Trie une palette selon la perception humaine
    """
    # Conversion RGB → LAB
    palette_lab = []
    for color in palette_rgb:
        lab = rgb_to_lab(color.reshape(1,1,3))[0,0]
        palette_lab.append(lab)

    palette_lab = np.array(palette_lab)

    # Tri : luminance → saturation → teinte
    sorted_indices = np.lexsort((
        palette_lab[:,2],  # b* (jaune-bleu)
        palette_lab[:,1],  # a* (rouge-vert)
        palette_lab[:,0]   # L* (luminance)
    ))

    return palette_rgb[sorted_indices]
```

### 8.3.3 Harmonies colorimétriques

**Génération d'harmonies :**
```python
def generate_color_harmonies(base_color_hsv, harmony_type='complementary'):
    """
    Génère des harmonies colorimétriques
    """
    h, s, v = base_color_hsv

    harmonies = {
        'complementary': [(h + 180) % 360],
        'triadic': [(h + 120) % 360, (h + 240) % 360],
        'tetradic': [(h + 90) % 360, (h + 180) % 360, (h + 270) % 360],
        'analogous': [(h + 30) % 360, (h - 30) % 360],
        'split_complementary': [(h + 150) % 360, (h + 210) % 360]
    }

    colors = []
    for harmony_h in harmonies[harmony_type]:
        # Variation de saturation et luminance
        for s_var in [s, min(s + 0.2, 1.0), max(s - 0.2, 0.0)]:
            for v_var in [v, min(v + 0.2, 1.0), max(v - 0.2, 0.0)]:
                color = colorsys.hsv_to_rgb(harmony_h/360, s_var, v_var)
                colors.append(color)

    return colors
```

---

## 8.4 Analyse statistique des couleurs

### 8.4.1 Moments colorimétriques

**Moments invariants :**
```python
def color_moments(image, order=4):
    """
    Calcule les moments colorimétriques invariants
    """
    moments = []

    for channel in range(3):  # R, G, B
        channel_data = image[:,:,channel].astype(float)

        # Moments statistiques
        mean = np.mean(channel_data)
        std = np.std(channel_data)
        skewness = np.mean(((channel_data - mean) / std) ** 3)
        kurtosis = np.mean(((channel_data - mean) / std) ** 4) - 3

        # Moments géométriques
        for p in range(1, order//2 + 1):
            for q in range(p + 1):
                moment = np.mean(channel_data ** p * (np.arange(channel_data.shape[0])[:,None] ** q))
                moments.append(moment)

        moments.extend([mean, std, skewness, kurtosis])

    return np.array(moments)
```

### 8.4.2 Analyse en composantes principales

**ACP pour réduction dimensionnelle :**
```python
from sklearn.decomposition import PCA

def pca_color_analysis(image):
    """
    Analyse en composantes principales des couleurs
    """
    # Reshape pixels
    pixels = image.reshape(-1, 3)

    # ACP
    pca = PCA(n_components=3)
    pca_result = pca.fit_transform(pixels)

    # Variance expliquée
    variance_ratio = pca.explained_variance_ratio_

    # Composantes principales
    components = pca.components_

    # Reconstruction
    reconstructed = pca.inverse_transform(pca_result).reshape(image.shape)

    return {
        'pca_result': pca_result,
        'variance_ratio': variance_ratio,
        'components': components,
        'reconstructed': reconstructed
    }
```

### 8.4.3 Distribution spatiale des couleurs

**Analyse de texture colorée :**
```python
def color_texture_analysis(image, window_size=8):
    """
    Analyse de la distribution spatiale des couleurs
    """
    h, w = image.shape[:2]

    # Grille de fenêtres
    features = []

    for i in range(0, h - window_size + 1, window_size):
        for j in range(0, w - window_size + 1, window_size):
            window = image[i:i+window_size, j:j+window_size]

            # Statistiques par fenêtre
            for channel in range(3):
                mean = np.mean(window[:,:,channel])
                std = np.std(window[:,:,channel])
                entropy = -np.sum(np.histogram(window[:,:,channel], 16)[0] *
                                np.log2(np.histogram(window[:,:,channel], 16)[0] + 1e-10))

                features.extend([mean, std, entropy])

    return np.array(features)
```

---

## 8.5 Applications computationnelles

### 8.5.1 Recherche d'images par couleur

**Indexation colorimétrique :**
```python
def build_color_index(image_database):
    """
    Construit un index de recherche par couleur
    """
    index = {}

    for image_path in image_database:
        image = cv2.imread(image_path)

        # Extraction caractéristiques
        palette = extract_palette_histogram(image, 5)
        moments = color_moments(image)
        histogram = cv2.calcHist([image], [0,1,2], None, [8,8,8], [0,256,0,256,0,256])

        # Indexation
        index[image_path] = {
            'palette': palette,
            'moments': moments,
            'histogram': histogram.flatten()
        }

    return index
```

**Recherche par similarité :**
```python
def search_by_color(query_image, color_index, method='histogram'):
    """
    Recherche d'images similaires par couleur
    """
    # Caractéristiques de la requête
    if method == 'histogram':
        query_hist = cv2.calcHist([query_image], [0,1,2], None, [8,8,8], [0,256,0,256,0,256])
        query_hist = query_hist.flatten()
        query_hist /= np.sum(query_hist)  # Normalisation

    elif method == 'moments':
        query_hist = color_moments(query_image)

    # Similarité avec l'index
    similarities = {}
    for image_path, features in color_index.items():
        if method == 'histogram':
            similarity = cv2.compareHist(query_hist, features['histogram'],
                                       cv2.HISTCMP_CORREL)
        elif method == 'moments':
            similarity = -np.linalg.norm(query_hist - features['moments'])

        similarities[image_path] = similarity

    # Tri par similarité
    return sorted(similarities.items(), key=lambda x: x[1], reverse=True)
```

### 8.5.2 Quantification et compression

**Palette adaptative :**
```python
def adaptive_palette_quantization(image, n_colors=256):
    """
    Quantification avec palette adaptative (Median Cut)
    """
    # Implémentation de l'algorithme Median Cut
    pixels = image.reshape(-1, 3)

    # Tri initial par canal dominant
    ranges = [np.ptp(pixels[:, i]) for i in range(3)]
    sort_channel = np.argmax(ranges)

    # Division récursive
    def median_cut(pixels_subset, depth=0):
        if len(pixels_subset) <= n_colors or depth > 8:
            return [np.mean(pixels_subset, axis=0)]

        # Trouver le canal avec la plus grande variance
        ranges = [np.ptp(pixels_subset[:, i]) for i in range(3)]
        sort_channel = np.argmax(ranges)

        # Tri et division
        sorted_pixels = pixels_subset[pixels_subset[:, sort_channel].argsort()]
        median_idx = len(sorted_pixels) // 2

        return (median_cut(sorted_pixels[:median_idx], depth+1) +
                median_cut(sorted_pixels[median_idx:], depth+1))

    # Calcul de la palette
    palette = median_cut(pixels)

    # Assignation des couleurs
    quantized = np.zeros_like(pixels)
    for i, pixel in enumerate(pixels):
        distances = [np.linalg.norm(pixel - color) for color in palette]
        quantized[i] = palette[np.argmin(distances)]

    return quantized.reshape(image.shape), np.array(palette)
```

### 8.5.3 Évaluation de qualité colorimétrique

**Métriques de qualité :**
```python
def color_quality_metrics(original, quantized):
    """
    Évalue la qualité de la quantification colorimétrique
    """
    # MSE
    mse = np.mean((original.astype(float) - quantized.astype(float)) ** 2)

    # PSNR (Peak Signal-to-Noise Ratio)
    if mse > 0:
        psnr = 20 * np.log10(255 / np.sqrt(mse))
    else:
        psnr = float('inf')

    # SSIM (Structural Similarity Index)
    from skimage.metrics import structural_similarity as ssim
    ssim_value = ssim(original, quantized, multichannel=True)

    # ΔE moyen
    original_lab = cv2.cvtColor(original, cv2.COLOR_RGB2LAB)
    quantized_lab = cv2.cvtColor(quantized, cv2.COLOR_RGB2LAB)

    delta_e_values = []
    for i in range(min(1000, original.shape[0] * original.shape[1])):  # Échantillon
        y, x = i // original.shape[1], i % original.shape[1]
        delta_e = delta_e_76(original_lab[y,x], quantized_lab[y,x])
        delta_e_values.append(delta_e)

    return {
        'MSE': mse,
        'PSNR': psnr,
        'SSIM': ssim_value,
        'Delta_E_mean': np.mean(delta_e_values)
    }
```

---

## 8.6 Synthèse du chapitre

### Points clés à retenir

1. **Colorimétrie** : mesure quantitative des couleurs (CIE XYZ, LAB)
2. **Différences perceptuelles** : ΔE76, ΔE2000
3. **Clustering** : K-Means, spectral, DBSCAN pour les couleurs
4. **Extraction de palettes** : méthodes perceptuelles et harmoniques
5. **Analyse statistique** : moments, ACP, distribution spatiale

### Exercice pratique

1. Analysez une image avec différentes méthodes de clustering
2. Comparez les palettes obtenues
3. Évaluez la qualité avec les métriques ΔE
4. Générer des harmonies colorimétriques

### Questions de réflexion

- Comment améliorer la perceptibilité des algorithmes de clustering ?
- Quelles métriques pour évaluer la qualité d'une palette ?
- Comment adapter les méthodes à différents contextes culturels ?

### Prochain chapitre

Maintenant que nous maîtrisons la colorimétrie computationnelle, explorons **la reconstruction de couleurs perdues avec l'IA**.

---

## 📚 Références et lectures complémentaires

- **Colorimetry: Understanding the CIE System** de János Schanda
- **Computer Color** de Roy Berns
- **Digital Color Management** de Giorgianni & Madden
- Papers sur la colorimétrie computationnelle

---

*« La couleur n'est pas un accident, c'est une science. »* - Citation technique
