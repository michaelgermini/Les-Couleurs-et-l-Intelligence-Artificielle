# 📘 Chapitre 6 : Comment les IA "voient" les couleurs

## Introduction

Si l'œil humain perçoit les couleurs comme une expérience sensorielle riche et subjective, les intelligences artificielles les traitent de manière complètement différente. Comment les machines "voient" et interprètent les couleurs ? Quelles sont les différences fondamentales avec la perception humaine ?

Dans ce chapitre, nous explorerons les mécanismes de la vision artificielle et comprendrons comment les algorithmes extraient et utilisent l'information colorimétrique.

---

## 6.1 De la lumière aux pixels

### 6.1.1 Acquisition de l'image

**Capteurs électroniques :**
- **CCD (Charge-Coupled Device)** : conversion photon → électrons
- **CMOS (Complementary Metal-Oxide-Semiconductor)** : technologie dominante actuelle
- **Foveon** : capture les 3 couleurs sur chaque pixel

```python
# Représentation d'un pixel RGB
pixel = {
    'rouge': 255,    # Intensité 0-255
    'vert': 128,     # Intensité 0-255
    'bleu': 64       # Intensité 0-255
}

# Matrice d'image (hauteur × largeur × canaux)
image_rgb = np.array([
    [[255, 0, 0], [0, 255, 0], [0, 0, 255]],  # Ligne 1
    [[128, 128, 128], [255, 255, 255], [0, 0, 0]]  # Ligne 2
])
```

### 6.1.2 Filtre de Bayer

La plupart des capteurs utilisent le **filtre de Bayer** :
```
R G R G R G ...
G B G B G B ...
R G R G R G ...
G B G B G B ...
```

**Dématriçage (debayering) :**
- Interpolation pour obtenir R, G, B complets
- Algorithmes : linéaire, bicubique, adaptatif
- Artefacts possibles : moiré, fausses couleurs

```python
def debayer_simple(bayer_image):
    """
    Dématriçage simple par interpolation
    """
    height, width = bayer_image.shape

    # Création des canaux RGB
    r = np.zeros((height, width))
    g = np.zeros((height, width))
    b = np.zeros((height, width))

    # Extraction selon le motif RGGB
    r[::2, ::2] = bayer_image[::2, ::2]  # Rouge
    b[1::2, 1::2] = bayer_image[1::2, 1::2]  # Bleu
    g[::2, 1::2] = bayer_image[::2, 1::2]  # Vert (lignes paires)
    g[1::2, ::2] = bayer_image[1::2, ::2]  # Vert (lignes impaires)

    # Interpolation manquante
    r[1::2, :] = (r[::2, :] + np.roll(r[::2, :], 1, axis=0))[1::2, :]
    # ... (interpolation pour G et B)

    return np.stack([r, g, b], axis=2)
```

### 6.1.3 Espace colorimétrique natif

**sRGB** : standard pour les images numériques
- Gamma 2.2 pour compenser la réponse non linéaire des écrans
- Point blanc D65 (6500K)
- Gamut limité mais universel

**Adobe RGB** : gamut plus large (50% de plus que sRGB)
- Préféré pour la photographie professionnelle
- Meilleure reproduction des verts et cyans

**ProPhoto RGB** : gamut très étendu
- Couvre presque tout l'espace visible humain
- Recommandé pour l'archivage

💡 **Conseil** : Travaillez en ProPhoto RGB pour l'édition, convertissez en sRGB pour le web !

---

## 6.2 Extraction des caractéristiques colorimétriques

### 6.2.1 Histogrammes de couleurs

**Histogramme RGB :**
```python
import cv2
import matplotlib.pyplot as plt

def calculer_histogramme(image):
    """
    Calcule l'histogramme RGB d'une image
    """
    # Calcul des histogrammes pour chaque canal
    hist_r = cv2.calcHist([image], [0], None, [256], [0, 256])
    hist_g = cv2.calcHist([image], [1], None, [256], [0, 256])
    hist_b = cv2.calcHist([image], [2], None, [256], [0, 256])

    return hist_r, hist_g, hist_b

# Visualisation
plt.figure(figsize=(12, 4))
for i, color in enumerate(['r', 'g', 'b']):
    plt.subplot(1, 3, i+1)
    plt.plot(hist_r if i==0 else hist_g if i==1 else hist_b, color=color)
    plt.title(f'Histogramme {color.upper()}')
plt.tight_layout()
```

**Moments de couleur :**
- Moyenne, variance, skewness, kurtosis
- Invariants aux transformations géométriques
- Utilisés pour la recherche d'images par contenu

```python
def moments_couleur(image, ordre=3):
    """
    Calcule les moments de couleur
    """
    moments = []
    for canal in range(3):  # R, G, B
        canal_data = image[:,:,canal].flatten()
        for i in range(1, ordre+1):
            moment = np.mean(canal_data ** i)
            moments.append(moment)
    return moments
```

### 6.2.2 Descripteurs de texture colorée

**Matrice de cooccurrence GLCM :**
```python
from skimage.feature import graycomatrix, graycoprops

def texture_coloree(image):
    """
    Extrait des caractéristiques de texture colorée
    """
    textures = []
    for canal in range(3):
        # Conversion en niveaux de gris pour ce canal
        gris = image[:,:,canal]

        # Matrice de cooccurrence
        glcm = graycomatrix(gris, distances=[1], angles=[0, np.pi/4, np.pi/2, 3*np.pi/4])

        # Propriétés de texture
        contraste = graycoprops(glcm, 'contrast')[0, 0]
        dissimilarite = graycoprops(glcm, 'dissimilarity')[0, 0]
        homogeneite = graycoprops(glcm, 'homogeneity')[0, 0]
        energie = graycoprops(glcm, 'energy')[0, 0]

        textures.extend([contraste, dissimilarite, homogeneite, energie])

    return textures
```

### 6.2.3 Espaces colorimétriques perceptuels

**Conversion vers LAB :**
```python
def rgb_vers_lab_rapide(image_rgb):
    """
    Conversion RGB vers LAB optimisée
    """
    # Normalisation 0-1
    rgb = image_rgb.astype(np.float32) / 255.0

    # Matrice de transformation XYZ
    matrice_xyz = np.array([
        [0.4124, 0.3576, 0.1805],
        [0.2126, 0.7152, 0.0722],
        [0.0193, 0.1192, 0.9505]
    ])

    # Application gamma
    rgb = np.where(rgb > 0.04045, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)

    # RGB → XYZ
    xyz = np.dot(rgb, matrice_xyz.T)
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])  # Référence D65

    # XYZ → LAB
    def f_xyz(x):
        return np.where(x > 0.008856, x ** (1/3), (7.787 * x) + (16/116))

    fx, fy, fz = f_xyz(xyz[:,:,0]), f_xyz(xyz[:,:,1]), f_xyz(xyz[:,:,2])

    lab = np.zeros_like(xyz)
    lab[:,:,0] = 116 * fy - 16  # L*
    lab[:,:,1] = 500 * (fx - fy)  # a*
    lab[:,:,2] = 200 * (fy - fz)  # b*

    return lab
```

**Avantages du LAB pour l'IA :**
- Espace perceptuellement uniforme
- Distance euclidienne = différence perceptive
- Séparation luminance/chrominance

---

## 6.3 Perception différentielle humain vs machine

### 6.3.1 Différences fondamentales

| Aspect | Humain | Machine |
|--------|--------|---------|
| **Spectre** | Visible (400-700nm) | Étendu (UV, IR possible) |
| **Résolution** | ~130 millions de cellules | Limitée par capteur |
| **Adaptation** | Chromatique, lumineuse | Numérique fixe |
| **Contexte** | Interprétation sémantique | Calculs mathématiques |
| **Fatigue** | Adaptation, fatigue visuelle | Stable, reproductible |

### 6.3.2 Métamérisme

**Métamérisme spectral :**
- Couleurs identiques pour l'humain, spectres différents
- Problème majeur pour la reproduction couleur
- L'IA peut détecter ces différences

```python
def detecter_metamerisme(image1, image2, illuminant1='D65', illuminant2='A'):
    """
    Détecte les différences de métamérisme
    """
    # Conversion spectral
    spectre1 = rgb_vers_spectre(image1, illuminant1)
    spectre2 = rgb_vers_spectre(image2, illuminant2)

    # Comparaison spectrale
    difference_spectrale = np.abs(spectre1 - spectre2)

    # Seuil de métamérisme
    return np.mean(difference_spectrale) > seuil_metamerie
```

### 6.3.3 Constante de couleur

**Constante chromatique humaine :**
- L'humain perçoit les couleurs constantes malgré les changements d'éclairage
- Mécanisme complexe impliquant mémoire et contexte
- L'IA doit apprendre cette invariance

**Algorithmes de balance des blancs :**
```python
def balance_blancs_gray_world(image):
    """
    Balance des blancs par méthode Gray World
    """
    r, g, b = cv2.split(image)

    # Moyennes des canaux
    mean_r = np.mean(r)
    mean_g = np.mean(g)
    mean_b = np.mean(b)

    # Facteur de correction (supposé gris = G)
    scale_r = mean_g / mean_r if mean_r > 0 else 1
    scale_b = mean_g / mean_b if mean_b > 0 else 1

    # Application
    r_corrected = cv2.convertScaleAbs(r, alpha=scale_r)
    b_corrected = cv2.convertScaleAbs(b, alpha=scale_b)

    return cv2.merge([r_corrected, g, b_corrected])
```

---

## 6.4 Représentation et quantification

### 6.4.1 Quantification des couleurs

**K-Means clustering :**
```python
from sklearn.cluster import KMeans

def quantifier_couleurs(image, n_couleurs=8):
    """
    Réduit le nombre de couleurs par clustering K-Means
    """
    # Reshape pour clustering
    pixels = image.reshape(-1, 3)

    # Clustering
    kmeans = KMeans(n_clusters=n_couleurs, random_state=42)
    labels = kmeans.fit_predict(pixels)

    # Centroides (couleurs principales)
    couleurs_principales = kmeans.cluster_centers_.astype(int)

    # Reconstruction
    image_quantifiee = couleurs_principales[labels].reshape(image.shape)

    return image_quantifiee, couleurs_principales
```

**Palette extraction :**
```python
def extraire_palette(image, n_couleurs=5):
    """
    Extrait une palette de couleurs représentatives
    """
    # Quantification
    _, palette_rgb = quantifier_couleurs(image, n_couleurs)

    # Conversion LAB pour tri perceptuel
    palette_lab = []
    for couleur in palette_rgb:
        lab = rgb_vers_lab(couleur.reshape(1,1,3))[0,0]
        palette_lab.append(lab)

    # Tri par luminance puis teinte
    palette_lab = np.array(palette_lab)
    indices_tries = np.lexsort((palette_lab[:,2], palette_lab[:,1], palette_lab[:,0]))

    return palette_rgb[indices_tries]
```

### 6.4.2 Descripteurs colorimétriques

**Moments de couleur :**
```python
def descripteur_moments(image):
    """
    Calcule les moments de couleur invariants
    """
    moments = []

    for canal in range(3):
        canal_data = image[:,:,canal].astype(float)

        # Moments statistiques
        mean = np.mean(canal_data)
        std = np.std(canal_data)
        skewness = np.mean(((canal_data - mean) / std) ** 3)
        kurtosis = np.mean(((canal_data - mean) / std) ** 4) - 3

        moments.extend([mean, std, skewness, kurtosis])

    return moments
```

**Histogramme 3D :**
```python
def histogramme_3d(image, bins=8):
    """
    Histogramme 3D RGB pour recherche d'images
    """
    # Quantification
    image_quant = (image / (256 // bins)).astype(int)

    # Histogramme
    hist = np.zeros((bins, bins, bins))

    for i in range(image.shape[0]):
        for j in range(image.shape[1]):
            r, g, b = image_quant[i, j]
            hist[r, g, b] += 1

    # Normalisation
    hist = hist / np.sum(hist)

    return hist.flatten()
```

---

## 6.5 Applications et limites

### 6.5.1 Avantages de la vision machine

- **Objectivité** : mesures reproductibles
- **Précision** : quantification exacte
- **Rapidité** : traitement en temps réel
- **Multispectral** : au-delà du visible
- **Fatigue nulle** : performance constante

### 6.5.2 Limites et défis

- **Manque de contexte** : interprétation sémantique
- **Sensibilité aux conditions** : éclairage, angle
- **Artefacts numériques** : compression, bruit
- **Perception différentielle** : métamérisme invisible

### 6.5.3 Améliorations modernes

**Deep Learning pour la vision :**
- Réseaux de neurones pour la compréhension
- Transfer Learning depuis ImageNet
- Adaptation aux conditions variables

**Capteurs avancés :**
- Hyperspectral imaging
- Polarisation
- TOF (Time of Flight)

---

## 6.6 Synthèse du chapitre

### Points clés à retenir

1. **Acquisition** : capteurs CCD/CMOS avec filtre de Bayer
2. **Représentation** : espaces RGB, LAB, HSV selon les besoins
3. **Extraction** : histogrammes, moments, textures
4. **Différences** : perception machine vs humaine
5. **Applications** : quantification, recherche, analyse

### Exercice pratique

Analysez cette image avec les méthodes vues :
1. Extraire les 5 couleurs dominantes
2. Calculer les moments de couleur
3. Évaluer le contraste global
4. Comparer avec la perception humaine

### Questions de réflexion

- Comment l'IA peut-elle apprendre la "constante de couleur" ?
- Quelles améliorations apporter à la vision machine ?
- Comment combiner perception humaine et artificielle ?

### Prochain chapitre

Maintenant que nous comprenons comment l'IA perçoit les couleurs, explorons **l'analyse d'image par réseaux de neurones convolutifs**.

---

## 📚 Références et lectures complémentaires

- **Computer Vision: Algorithms and Applications** de Richard Szeliski
- **Digital Image Processing** de Rafael Gonzalez
- **Color in Computer Vision** de Theo Gevers
- Documentation OpenCV et scikit-image

---

*« Une machine peut voir une couleur, mais peut-elle la comprendre ? »* - Question philosophique
