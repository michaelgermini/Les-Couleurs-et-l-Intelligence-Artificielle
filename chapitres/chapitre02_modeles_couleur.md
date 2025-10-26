# 📘 Chapitre 2 : Les modèles de couleur

## Introduction

Maintenant que nous comprenons la physique de la lumière, comment représenter mathématiquement les couleurs ? Les **modèles de couleur** sont des systèmes de coordonnées permettant de décrire, manipuler et reproduire les couleurs de manière précise.

Dans ce chapitre, nous explorerons les principaux modèles : RGB, CMYK, LAB, HSL, et comprendrons quand et pourquoi les utiliser.

---

## 2.1 Le modèle RGB (Rouge, Vert, Bleu)

### 2.1.1 Principes fondamentaux

Le modèle **RGB** est **additif** : les couleurs sont créées en additionnant des lumières colorées :

- **R (Red)** : 0-255 (8 bits)
- **G (Green)** : 0-255 (8 bits)
- **B (Blue)** : 0-255 (8 bits)

**Espace colorimétrique total :** 256³ = 16 777 216 couleurs

```python
# Exemple en Python
import numpy as np

# Rouge pur
rouge = np.array([255, 0, 0])

# Vert pur
vert = np.array([0, 255, 0])

# Bleu pur
bleu = np.array([0, 0, 255])

# Blanc (addition de toutes les couleurs)
blanc = np.array([255, 255, 255])

# Noir (absence de couleur)
noir = np.array([0, 0, 0])
```

### 2.1.2 Applications du RGB

- **Écrans** : téléviseurs, moniteurs, smartphones
- **Caméras** : capteurs CCD/CMOS
- **Traitement d'image** : OpenCV, PIL
- **Web** : codes hexadécimaux (#RRGGBB)

### 2.1.3 Limitations du RGB

- **Non perceptuel** : distance euclidienne ≠ perception humaine
- **Dépendant du dispositif** : même RGB ≠ même couleur sur différents écrans
- **Gamut limité** : ne couvre pas toutes les couleurs visibles

💡 **Conseil** : Utilisez RGB pour l'affichage numérique, mais pas pour l'analyse perceptive !

---

## 2.2 Le modèle CMYK (Cyan, Magenta, Jaune, Noir)

### 2.2.1 Principes soustractifs

Contrairement au RGB, le **CMYK** est **soustractif** :

- **C (Cyan)** : oppose le rouge
- **M (Magenta)** : oppose le vert
- **Y (Yellow)** : oppose le bleu
- **K (Black/Key)** : améliore la qualité

```math
\text{Couleur perçue} = \text{Lumière blanche} - (\text{C} + \text{M} + \text{Y})
```

### 2.2.2 Calcul des composantes

Pour convertir RGB vers CMYK :

```python
def rgb_to_cmyk(r, g, b):
    # Normalisation 0-1
    r, g, b = r/255.0, g/255.0, b/255.0

    # Noir maximum
    k = 1 - max(r, g, b)

    # Composantes CMY
    c = (1 - r - k) / (1 - k) if k < 1 else 0
    m = (1 - g - k) / (1 - k) if k < 1 else 0
    y = (1 - b - k) / (1 - k) if k < 1 else 0

    # Conversion 0-100%
    return c*100, m*100, y*100, k*100
```

### 2.2.3 Utilisations du CMYK

- **Impression** : offset, jet d'encre, laser
- **Design graphique** : Adobe Illustrator, InDesign
- **Pré-presse** : séparation des couleurs

⚠️ **Attention** : Ne jamais convertir directement RGB → CMYK sans gestion de profil colorimétrique !

---

## 2.3 Le modèle LAB (CIE L*a*b*)

### 2.3.1 Espace perceptuel

Le **LAB** est conçu pour être **perceptuellement uniforme** :

- **L (Lightness)** : luminosité (0 = noir, 100 = blanc)
- **a*** : axe rouge-vert (-128 = vert, +127 = rouge)
- **b*** : axe jaune-bleu (-128 = bleu, +127 = jaune)

### 2.3.2 Avantages du LAB

```math
\Delta E_{ab}^* = \sqrt{(L_2^* - L_1^*)^2 + (a_2^* - a_1^*)^2 + (b_2^* - b_1^*)^2}
```

- **Uniformité perceptive** : ΔE = 1 correspond à une différence juste perceptible
- **Indépendant du périphérique** : même couleur = mêmes valeurs LAB
- **Gamut étendu** : couvre toutes les couleurs visibles

### 2.3.3 Conversion RGB vers LAB

```python
def rgb_to_lab(r, g, b):
    # Conversion RGB → XYZ (standard CIE 1931)
    r, g, b = r/255.0, g/255.0, b/255.0

    def gamma_correct(channel):
        return ((channel + 0.055) / 1.055) ** 2.4 if channel > 0.04045 else channel / 12.92

    r, g, b = gamma_correct(r), gamma_correct(g), gamma_correct(b)

    x = r * 0.4124 + g * 0.3576 + b * 0.1805
    y = r * 0.2126 + g * 0.7152 + b * 0.0722
    z = r * 0.0193 + g * 0.1192 + b * 0.9505

    # XYZ → LAB
    def f(t):
        return t ** (1/3) if t > 0.008856 else (7.787 * t) + (16/116)

    fx, fy, fz = f(x/0.95047), f(y/1.0), f(z/1.08883)

    L = 116 * fy - 16
    a = 500 * (fx - fy)
    b = 200 * (fy - fz)

    return L, a, b
```

💡 **Conseil** : Utilisez LAB pour comparer des couleurs et mesurer des différences perceptives !

---

## 2.4 Le modèle HSL/HSV (Teinte, Saturation, Luminosité/Valeur)

### 2.4.1 Représentation intuitive

**HSL (Hue, Saturation, Lightness) :**
- **H (Hue)** : teinte (0-360°) sur le cercle chromatique
- **S (Saturation)** : pureté (0% = gris, 100% = couleur pure)
- **L (Lightness)** : luminosité (0% = noir, 100% = blanc)

**HSV (Hue, Saturation, Value) :**
- **V (Value)** : valeur/intensité maximale

### 2.4.2 Applications artistiques

```python
import colorsys

def rgb_to_hsl(r, g, b):
    r, g, b = r/255.0, g/255.0, b/255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h*360, s*100, l*100
```

- **Design d'interface** : palettes harmonieuses
- **Retouche photo** : ajustements intuitifs
- **Génération de palettes** : algorithmes de couleurs analogues

### 2.4.3 Cercle chromatique

```
   Rouge (0°)
Vert (120°)   Jaune (60°)
   Bleu (240°)
  Magenta (300°)
```

✓ **Bonne pratique** : HSL est idéal pour créer des variations de couleurs harmonieuses !

---

## 2.5 Comparaison des modèles

### 2.5.1 Tableau comparatif

| Modèle | Type | Usage principal | Avantages | Limites |
|--------|------|----------------|-----------|---------|
| RGB | Additif | Écrans, web | Simple, universel | Non perceptuel |
| CMYK | Soustractif | Impression | Précis pour l'impression | Coûteux, limité |
| LAB | Perceptuel | Mesure, analyse | Uniforme, indépendant | Complexe |
| HSL | Artistique | Design, palettes | Intuitif, harmonieux | Moins précis |

### 2.5.2 Cas d'usage optimaux

- **Web design** : RGB + HSL
- **Impression professionnelle** : CMYK avec profils ICC
- **Analyse d'image** : LAB pour les différences perceptives
- **Génération créative** : HSL pour l'harmonie

---

## 2.6 Profils colorimétriques (ICC)

### 2.6.1 Gestion des couleurs

Les profils ICC corrigent les différences entre périphériques :

```python
from PIL import Image, ImageCms

# Conversion avec profil ICC
def convert_with_icc(image_path, from_profile, to_profile):
    img = Image.open(image_path)
    img = ImageCms.profileToProfile(img, from_profile, to_profile)
    return img
```

### 2.6.2 Flux de travail colorimétrique

1. **Capture** : caméra/scan avec profil source
2. **Édition** : espace de travail (Adobe RGB, ProPhoto RGB)
3. **Conversion** : profil destination (écran, imprimante)
4. **Sortie** : rendu final

⚠️ **Attention** : Travaillez toujours en couleurs 16 bits pour éviter la postérisation !

---

## 2.7 Synthèse du chapitre

### Points clés à retenir

1. **RGB additif** vs **CMYK soustractif**
2. **LAB perceptuel** pour l'analyse et la mesure
3. **HSL intuitif** pour la création artistique
4. **Gestion des profils** ICC pour la fidélité
5. **Conversion** nécessite des calculs mathématiques précis

### Exercice pratique

Convertissez la couleur RGB(128, 64, 255) dans tous les modèles :
- RGB → CMYK : C≈50%, M≈75%, Y≈0%, K≈0%
- RGB → LAB : L≈65, a≈75, b≈-65
- RGB → HSL : H≈260°, S≈75%, L≈60%

### Questions de réflexion

- Comment l'IA peut-elle utiliser ces modèles pour comprendre les couleurs ?
- Quel modèle choisir pour l'analyse automatique d'images ?
- Comment les différences perceptives influencent-elles les algorithmes de vision ?

### Prochain chapitre

Maintenant que nous maîtrisons les modèles mathématiques des couleurs, explorons leur impact psychologique et émotionnel sur l'être humain.

---

## 📚 Références et lectures complémentaires

- **Color Science** de Wyszecki & Stiles
- **Digital Color Management** de Giorgianni & Madden
- Spécifications CIE (Commission Internationale de l'Éclairage)
- Documentation OpenCV et scikit-image

---

*« Les couleurs, comme les traits, suivent les changements des émotions. »* - Pablo Picasso
