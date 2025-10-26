# 📘 Chapitre 5 : Le rôle du contraste, du ton et de la saturation

## Introduction

Au-delà de la couleur elle-même, la **perception visuelle** dépend crucialement de facteurs comme le contraste, le ton et la saturation. Ces éléments déterminent comment nous percevons et interprétons les couleurs dans leur contexte.

Dans ce chapitre, nous explorerons les mécanismes perceptuels qui influencent notre expérience des couleurs et leurs implications pour l'IA et le design.

---

## 5.1 Le contraste : Fondement de la vision

### 5.1.1 Définition et types

**Contraste tonique :**
- Différence de luminance entre zones adjacentes
- Mesuré par le rapport : C = (L_max - L_min) / (L_max + L_min)
- Essentiel pour la lisibilité et la perception des formes

**Contraste chromatique :**
- Différence de teinte entre couleurs adjacentes
- Influence la séparation visuelle des objets
- Dépend de la perception des différences de longueur d'onde

```python
def calculer_contraste(luminance1, luminance2):
    """
    Calcule le contraste selon la formule de Michelson
    """
    return (luminance1 - luminance2) / (luminance1 + luminance2)
```

### 5.1.2 Contraste simultané

Phénomène où la perception d'une couleur est modifiée par les couleurs environnantes :

- **Fond coloré** : fait apparaître la couleur complémentaire
- **Assimilation** : couleur semble plus proche du fond
- **Contraste** : couleur semble plus différente du fond

**Exemple classique :**
```python
# Illusion de contraste simultané
gris_identique = [128, 128, 128]  # Même gris

# Sur fond noir : apparaît plus clair
# Sur fond blanc : apparaît plus foncé
# Sur fond coloré : prend la teinte complémentaire
```

### 5.1.3 Contraste successif (image rémanente)

- Vision prolongée d'une couleur crée son complément
- Base des illusions d'optique et de l'art cinétique
- Utilisé dans les tests de vision et la thérapie visuelle

💡 **Conseil** : Le contraste est plus important que la couleur absolue pour la perception !

---

## 5.2 La saturation : Intensité colorimétrique

### 5.2.1 Définition physique et perceptive

**Saturation physique :**
- Pureté spectrale d'une couleur
- Rapport entre la luminance monochromatique et la luminance totale
- S = 1 - (L_min / L_max) pour les couleurs spectrales

**Saturation perceptive :**
- Vivacité ou intensité apparente d'une couleur
- Influencée par le contexte lumineux et chromatique
- Mesurée en pourcentage (0% = gris, 100% = couleur pure)

```python
def calculer_saturation(r, g, b):
    """
    Calcul simplifié de la saturation RGB
    """
    max_rgb = max(r, g, b)
    min_rgb = min(r, g, b)

    if max_rgb == 0:
        return 0  # Noir

    luminance = (max_rgb + min_rgb) / 2
    saturation = (max_rgb - min_rgb) / max_rgb

    return saturation * 100
```

### 5.2.2 Effets psychologiques de la saturation

**Saturation élevée :**
- Stimule l'attention et l'excitation
- Augmente l'impact émotionnel
- Améliore la mémorisation
- Fatigue oculaire plus rapide

**Saturation faible :**
- Apaise et calme
- Favorise la concentration
- Donne une impression de sophistication
- Moins distrayante

### 5.2.3 Applications pratiques

**Design d'interface :**
```python
# Palette avec variations de saturation
couleurs_base = {
    'primaire': [255, 100, 50],      # Saturation élevée
    'secondaire': [200, 80, 40],    # Saturation moyenne
    'tertiaire': [150, 60, 30],     # Saturation faible
    'neutre': [100, 20, 10]         # Quasi-gris
}
```

**Marketing :**
- Produits de luxe : saturations modérées
- Produits ludiques : saturations élevées
- Produits professionnels : saturations faibles

⚠️ **Attention** : Saturation excessive peut causer une fatigue visuelle !

---

## 5.3 Le ton : Nuance et température

### 5.3.1 Définitions

**Ton (Hue) :**
- Position sur le cercle chromatique (0-360°)
- Détermine la "famille" de couleur (rouge, bleu, vert...)
- Correspond à la longueur d'onde dominante

**Température de couleur :**
- Mesurée en Kelvin (K)
- Chaud (> 5000K) : rouges, oranges, jaunes
- Froid (< 5000K) : bleus, verts, violets

```python
def analyser_ton(rgb):
    """
    Détermine le ton dominant d'une couleur RGB
    """
    r, g, b = rgb[0]/255, rgb[1]/255, rgb[2]/255
    max_val = max(r, g, b)

    if max_val == r:
        return "rouge"
    elif max_val == g:
        return "vert"
    else:
        return "bleu"
```

### 5.3.2 Harmonies tonales

**Harmonies complémentaires :**
- Couleurs opposées sur le cercle chromatique (180°)
- Rouge (0°) ↔ Cyan (180°)
- Bleu (240°) ↔ Jaune (60°)
- Contraste maximal, dynamisme élevé

**Harmonies analogues :**
- Couleurs adjacentes (30-60° d'écart)
- Bleu (240°), bleu-violet (270°), violet (300°)
- Harmonie naturelle, apaisante

**Harmonies triadiques :**
- Trois couleurs espacées de 120°
- Rouge (0°), jaune (120°), bleu (240°)
- Équilibre et vitalité

### 5.3.3 Température émotionnelle

**Couleurs chaudes :**
- Stimulent l'activité et la sociabilité
- Réduisent les distances perçues
- Augmentent l'appétit et la vigilance

**Couleurs froides :**
- Favorisent la concentration et la réflexion
- Augmentent les distances perçues
- Apaisent et relaxent

---

## 5.4 Luminance et valeur tonale

### 5.4.1 Concepts fondamentaux

**Luminance :**
- Quantité de lumière émise par une surface
- Mesurée en candela par mètre carré (cd/m²)
- Détermine la clarté perçue

**Valeur tonale :**
- Clarté relative d'une couleur sur une échelle de gris
- De 0 (noir pur) à 100 (blanc pur)
- Indépendante de la teinte

```python
def rgb_vers_niveau_gris(r, g, b):
    """
    Conversion RGB vers niveau de gris (luminance)
    """
    # Coefficients de luminance standard
    return 0.299 * r + 0.587 * g + 0.114 * b
```

### 5.4.2 Échelle de valeur

**Zones de valeur :**
- **Hautes lumières** (80-100) : zones les plus claires
- **Tons moyens** (40-60) : majorité de l'image
- **Ombres** (0-20) : zones les plus sombres

**Distribution de valeur :**
- **Images haute clé** : majorité des tons dans les valeurs élevées
- **Images basse clé** : majorité des tons dans les valeurs faibles
- **Images normale clé** : distribution équilibrée

### 5.4.3 Applications en IA

**Segmentation d'image :**
```python
import cv2
import numpy as np

def segmenter_par_valeur(image):
    # Conversion en niveaux de gris
    gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Seuillage par valeur
    _, binaire = cv2.threshold(gris, 127, 255, cv2.THRESH_BINARY)

    return binaire
```

**Amélioration de contraste :**
```python
def egalisation_histogramme(image):
    """
    Améliore le contraste par égalisation d'histogramme
    """
    # Conversion en YCrCb
    ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)

    # Égalisation du canal Y (luminance)
    ycrcb[:,:,0] = cv2.equalizeHist(ycrcb[:,:,0])

    # Conversion retour RGB
    return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)
```

---

## 5.5 Contraste et accessibilité

### 5.5.1 Normes WCAG

**Critères de contraste :**
- **AA** : contraste minimum 4.5:1 (texte normal)
- **AAA** : contraste minimum 7:1 (texte normal)
- **AA large** : contraste minimum 3:1 (texte large)

```python
def verifier_contraste_texte(fond, texte):
    """
    Vérifie si le contraste respecte les normes WCAG
    """
    l1 = luminance_relative(fond)
    l2 = luminance_relative(texte)

    ratio = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)

    return {
        'ratio': ratio,
        'AA': ratio >= 4.5,
        'AAA': ratio >= 7,
        'AA_large': ratio >= 3
    }
```

### 5.5.2 Daltonisme et perception

**Types de daltonisme :**
- **Protanopie** : confusion rouge-vert-noir
- **Deutéranopie** : confusion rouge-vert
- **Tritanopie** : confusion bleu-jaune

**Solutions d'adaptation :**
- Utilisation de symboles en plus des couleurs
- Contraste basé sur la luminance plutôt que la teinte
- Tests avec simulateurs de daltonisme

💡 **Conseil** : 8% de la population masculine est affectée par le daltonisme !

---

## 5.6 Applications en intelligence artificielle

### 5.6.1 Analyse de contraste automatique

```python
def analyser_contraste_image(image):
    """
    Analyse le contraste global d'une image
    """
    # Conversion en niveaux de gris
    gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Calcul de la variance (mesure du contraste)
    variance = np.var(gris)

    # Histogramme des valeurs
    hist = cv2.calcHist([gris], [0], None, [256], [0, 256])

    return {
        'variance': variance,
        'histogramme': hist,
        'contraste_evaluation': 'faible' if variance < 1000 else 'élevé'
    }
```

### 5.6.2 Amélioration automatique

**Correction gamma :**
```python
def correction_gamma(image, gamma=2.2):
    """
    Applique une correction gamma pour améliorer le contraste
    """
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255
                      for i in np.arange(0, 256)]).astype("uint8")

    return cv2.LUT(image, table)
```

**Amplification de contraste :**
```python
def amplification_contraste(image, alpha=1.5, beta=10):
    """
    Amplifie le contraste avec transformation linéaire
    """
    return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)
```

### 5.6.3 Génération de palettes harmonieuses

```python
def generer_palette_harmonieuse(ton_base, methode='complementaire'):
    """
    Génère une palette harmonieuse basée sur un ton de base
    """
    tons_base = [ton_base]

    if methode == 'complementaire':
        tons_base.append((ton_base + 180) % 360)
    elif methode == 'analogue':
        tons_base.extend([(ton_base + i*30) % 360 for i in [-1, 1]])
    elif methode == 'triadique':
        tons_base.extend([(ton_base + i*120) % 360 for i in [1, 2]])

    # Conversion en couleurs avec variations de saturation
    palette = []
    for ton in tons_base:
        for saturation in [30, 60, 90]:
            couleur = colorsys.hsv_to_rgb(ton/360, saturation/100, 0.8)
            palette.append(couleur)

    return palette
```

---

## 5.7 Synthèse du chapitre

### Points clés à retenir

1. **Contraste** : fondement de la perception visuelle
2. **Saturation** : intensité et impact émotionnel
3. **Ton** : position sur le cercle chromatique
4. **Luminance** : clarté et lisibilité
5. **Accessibilité** : contrastes adaptés pour tous

### Test de compréhension

Analysez cette combinaison :
- Fond : Gris moyen (#808080)
- Texte : Bleu clair (#87CEEB)
- Contraste : 2.8:1 (insuffisant pour AA)
- Solution : Texte plus foncé ou fond plus contrasté

### Questions de réflexion

- Comment l'IA peut-elle optimiser automatiquement le contraste des images ?
- Quel rôle jouent les illusions d'optique dans la compréhension de la vision ?
- Comment adapter les couleurs pour les personnes malvoyantes ?

### Prochain chapitre

Maintenant que nous maîtrisons les fondements perceptuels des couleurs, explorons comment **l'intelligence artificielle perçoit et traite les couleurs**.

---

## 📚 Références et lectures complémentaires

- **Vision Science** de Stephen Palmer
- **Color Appearance Models** de Mark Fairchild
- **Digital Color Management** de Giorgianni & Madden
- Normes WCAG 2.1 pour l'accessibilité

---

*« Le contraste est la base de toute vision. »* - Josef Albers
