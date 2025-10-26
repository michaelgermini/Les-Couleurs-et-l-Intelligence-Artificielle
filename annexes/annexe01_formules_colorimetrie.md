# 📘 Annexe 1 : Formules et calculs de colorimétrie

## Introduction

Cette annexe présente les formules mathématiques fondamentales de la colorimétrie, des espaces colorimétriques et des calculs de différences de couleurs. Ces formules sont essentielles pour comprendre et implémenter les algorithmes de traitement des couleurs.

---

## A1.1 Espace colorimétrique CIE 1931 XYZ

### A1.1.1 Conversion RGB vers XYZ

La conversion d'un espace RGB vers l'espace CIE XYZ s'effectue à l'aide d'une matrice de transformation linéaire :

```math
\begin{bmatrix}
X \\
Y \\
Z
\end{bmatrix}
=
\begin{bmatrix}
0.4124 & 0.3576 & 0.1805 \\
0.2126 & 0.7152 & 0.0722 \\
0.0193 & 0.1192 & 0.9505
\end{bmatrix}
\begin{bmatrix}
R' \\
G' \\
B'
\end{bmatrix}
```

Où R', G', B' sont les valeurs RGB linéaires après correction gamma :

```math
R' = \begin{cases}
\frac{R}{12.92} & \text{si } R \leq 0.04045 \\
\left(\frac{R + 0.055}{1.055}\right)^{2.4} & \text{sinon}
\end{cases}
```

### A1.1.2 Coordonnées chromatiques

Les coordonnées chromatiques (x, y) sont calculées à partir des valeurs XYZ :

```math
x = \frac{X}{X + Y + Z}
```

```math
y = \frac{Y}{X + Y + Z}
```

### A1.1.3 Conversion XYZ vers RGB

La conversion inverse XYZ vers RGB utilise la matrice inverse :

```math
\begin{bmatrix}
R \\
G \\
B
\end{bmatrix}
=
\begin{bmatrix}
3.2406 & -1.5372 & -0.4986 \\
-0.9689 & 1.8758 & 0.0415 \\
0.0557 & -0.2040 & 1.0570
\end{bmatrix}
\begin{bmatrix}
X \\
Y \\
Z
\end{bmatrix}
```

---

## A1.2 Espace colorimétrique LAB

### A1.2.1 Conversion XYZ vers LAB

L'espace LAB est calculé à partir de XYZ en utilisant les fonctions de transformation de CIE :

```math
L^* = 116 f\left(\frac{Y}{Y_n}\right) - 16
```

```math
a^* = 500 \left[f\left(\frac{X}{X_n}\right) - f\left(\frac{Y}{Y_n}\right)\right]
```

```math
b^* = 200 \left[f\left(\frac{Y}{Y_n}\right) - f\left(\frac{Z}{Z_n}\right)\right]
```

Où la fonction f est définie par :

```math
f(t) = \begin{cases}
\sqrt[3]{t} & \text{si } t > 0.008856 \\
\frac{7.787t + 16}{116} & \text{sinon}
\end{cases}
```

Et Y_n, X_n, Z_n sont les valeurs de référence pour l'illuminant (typiquement D65).

### A1.2.2 Conversion LAB vers XYZ

La conversion inverse LAB vers XYZ utilise :

```math
f^{-1}(t) = \begin{cases}
t^3 & \text{si } t > 0.206893 \\
\frac{116t - 16}{7.787} & \text{sinon}
\end{cases}
```

```math
\frac{X}{X_n} = f^{-1}\left(\frac{L^* + 16}{116} + \frac{a^*}{500}\right)
```

```math
\frac{Y}{Y_n} = f^{-1}\left(\frac{L^* + 16}{116}\right)
```

```math
\frac{Z}{Z_n} = f^{-1}\left(\frac{L^* + 16}{116} - \frac{b^*}{200}\right)
```

---

## A1.3 Différences colorimétriques

### A1.3.1 Delta E 76 (CIE 1976)

La différence colorimétrique ΔE*76 est calculée dans l'espace LAB :

```math
\Delta E_{76}^* = \sqrt{(L_2^* - L_1^*)^2 + (a_2^* - a_1^*)^2 + (b_2^* - b_1^*)^2}
```

### A1.3.2 Delta E 94 (CIE 1994)

La formule ΔE*94 introduit des facteurs de pondération :

```math
\Delta E_{94}^* = \sqrt{
\left(\frac{\Delta L^*}{k_L S_L}\right)^2 +
\left(\frac{\Delta C^*}{k_C S_C}\right)^2 +
\left(\frac{\Delta H^*}{k_H S_H}\right)^2
}
```

Où :
- ΔC* = √(Δa*² + Δb*²)
- ΔH* = √(ΔE*76² - ΔL*² - ΔC*²)
- Les facteurs k et S dépendent de l'application

### A1.3.3 Delta E 2000 (CIEDE2000)

La formule ΔE*00 est la plus complexe et perceptuellement uniforme :

```math
\Delta E_{00} = \sqrt{
\left(\frac{\Delta L'}{k_L S_L}\right)^2 +
\left(\frac{\Delta C'}{k_C S_C}\right)^2 +
\left(\frac{\Delta H'}{k_H S_H}\right)^2 +
R_T \left(\frac{\Delta C'}{k_C S_C}\right) \left(\frac{\Delta H'}{k_H S_H}\right)
}
```

Avec les corrections pour la rotation du point et les termes RT.

---

## A1.4 Espace colorimétrique HSV/HSL

### A1.4.1 Conversion RGB vers HSV

```math
\text{Max} = \max(R, G, B)
```

```math
\text{Min} = \min(R, G, B)
```

```math
\Delta = \text{Max} - \text{Min}
```

```math
V = \text{Max}
```

```math
S = \begin{cases}
0 & \text{si } \Delta = 0 \\
\frac{\Delta}{\text{Max}} & \text{sinon}
\end{cases}
```

```math
H = \begin{cases}
0 & \text{si } \Delta = 0 \\
60^\circ \times \left(\frac{G - B}{\Delta} + 0\right) & \text{si } \text{Max} = R \\
60^\circ \times \left(\frac{B - R}{\Delta} + 2\right) & \text{si } \text{Max} = G \\
60^\circ \times \left(\frac{R - G}{\Delta} + 4\right) & \text{si } \text{Max} = B
\end{cases}
```

### A1.4.2 Conversion RGB vers HSL

```math
L = \frac{\text{Max} + \text{Min}}{2}
```

```math
S = \begin{cases}
0 & \text{si } \Delta = 0 \\
\frac{\Delta}{2 - \text{Max} - \text{Min}} & \text{si } L < 0.5 \\
\frac{\Delta}{\text{Max} + \text{Min}} & \text{sinon}
\end{cases}
```

---

## A1.5 Modèles de mélange des couleurs

### A1.5.1 Mélange additif (RGB)

Pour le mélange additif de deux couleurs RGB :

```math
R_{\text{résultat}} = \min(255, R_1 + R_2)
```

```math
G_{\text{résultat}} = \min(255, G_1 + G_2)
```

```math
B_{\text{résultat}} = \min(255, B_1 + B_2)
```

### A1.5.2 Mélange soustractif (CMJN)

Pour le mélange soustractif :

```math
C_{\text{résultat}} = \min(100, C_1 + C_2)
```

```math
M_{\text{résultat}} = \min(100, M_1 + M_2)
```

```math
J_{\text{résultat}} = \min(100, J_1 + J_2)
```

```math
N_{\text{résultat}} = \min(100, N_1 + N_2)
```

---

## A1.6 Calculs de contraste et lisibilité

### A1.6.1 Ratio de contraste WCAG

Le ratio de contraste entre deux couleurs est calculé selon :

```math
\text{Contrast} = \frac{L_1 + 0.05}{L_2 + 0.05}
```

Où L1 et L2 sont les luminances relatives des couleurs, avec L1 > L2.

### A1.6.2 Luminance relative

La luminance relative d'une couleur RGB est :

```math
L = 0.2126 R' + 0.7152 G' + 0.0722 B'
```

Où R', G', B' sont les valeurs RGB après correction gamma.

---

## A1.7 Transformations géométriques colorimétriques

### A1.7.1 Rotation de teinte

La rotation de teinte dans l'espace HSV :

```math
H' = (H + \Delta H) \mod 360^\circ
```

### A1.7.2 Ajustement de saturation

L'ajustement de saturation :

```math
S' = S \times (1 + \Delta S)
```

### A1.7.3 Ajustement de luminance

L'ajustement de luminance (valeur) :

```math
V' = V \times (1 + \Delta V)
```

---

## A1.8 Calculs statistiques

### A1.8.1 Moments colorimétriques

Les moments colorimétriques d'ordre n pour un canal :

```math
\mu_n = \frac{1}{N} \sum_{i=1}^N (x_i - \bar{x})^n
```

Où N est le nombre de pixels et x_i les valeurs du canal.

### A1.8.2 Entropie colorimétrique

L'entropie d'une distribution de couleurs :

```math
H = -\sum_{i=0}^{255} p_i \log_2 p_i
```

Où p_i est la probabilité de la valeur i.

---

## A1.9 Formules de calibration

### A1.9.1 Température de couleur

La température de couleur approximative :

```math
T = \frac{1}{\lambda_{\text{max}}} \cdot \frac{hc}{k}
```

Où λ_max est la longueur d'onde du pic d'émission.

### A1.9.2 Balance des blancs

Correction de balance des blancs par canal :

```math
R' = R \times \frac{G_{\text{moyenne}}}{R_{\text{moyenne}}}
```

```math
B' = B \times \frac{G_{\text{moyenne}}}{B_{\text{moyenne}}}
```

---

## A1.10 Annexe : Constantes et valeurs de référence

### A1.10.1 Illuminants de référence CIE

**D65 (lumière du jour) :**
- X = 0.95047
- Y = 1.00000
- Z = 1.08883

**A (lumière incandescente) :**
- X = 1.09850
- Y = 1.00000
- Z = 0.35585

### A1.10.2 Matrices de transformation courantes

**sRGB vers XYZ :**
```math
\begin{bmatrix}
0.4124 & 0.3576 & 0.1805 \\
0.2126 & 0.7152 & 0.0722 \\
0.0193 & 0.1192 & 0.9505
\end{bmatrix}
```

**Adobe RGB vers XYZ :**
```math
\begin{bmatrix}
0.5767 & 0.1856 & 0.1882 \\
0.2974 & 0.6273 & 0.0753 \\
0.0270 & 0.0707 & 0.9412
\end{bmatrix}
```

---

## A1.11 Exercices d'application

### A1.11.1 Exercice 1 : Conversion RGB vers LAB

Convertir la couleur RGB(128, 64, 255) vers LAB :

1. RGB → XYZ : X=0.424, Y=0.248, Z=0.671
2. XYZ → LAB : L*=65.4, a*=75.2, b*=-65.1

### A1.11.2 Exercice 2 : Calcul de ΔE

Calculer ΔE*76 entre deux couleurs LAB :
- Couleur 1 : L*=50, a*=20, b*=30
- Couleur 2 : L*=55, a*=25, b*=35

ΔE*76 = √[(55-50)² + (25-20)² + (35-30)²] = 8.12

### A1.11.3 Exercice 3 : Contraste WCAG

Calculer le contraste entre #FFFFFF (blanc) et #808080 (gris) :

Luminance blanc = 1.0, Luminance gris = 0.215
Contraste = (1.0 + 0.05) / (0.215 + 0.05) = 3.96:1 (AA pour texte large)

---

*« Les mathématiques sont le langage secret des couleurs. »* - Citation technique
