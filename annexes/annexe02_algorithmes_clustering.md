# 📘 Annexe 2 : Algorithmes de clustering et analyse d'images

## Introduction

Cette annexe présente les algorithmes mathématiques utilisés pour le clustering colorimétrique et l'analyse d'images. Ces méthodes sont fondamentales pour l'extraction de palettes et la segmentation d'images.

---

## A2.1 Algorithme K-Means

### A2.1.1 Algorithme de base

L'algorithme K-Means partitionne n observations en k clusters où chaque observation appartient au cluster avec la moyenne la plus proche.

**Initialisation :**
1. Choisir k centroïdes initiaux μ₁, μ₂, ..., μk aléatoirement
2. Répéter jusqu'à convergence :

**Assignation :**
```math
c^{(i)} = \arg\min_j \|\mathbf{x}^{(i)} - \mu_j\|^2
```

**Mise à jour :**
```math
\mu_j = \frac{1}{|C_j|} \sum_{i \in C_j} \mathbf{x}^{(i)}
```

### A2.1.2 K-Means++ pour initialisation

**Initialisation intelligente :**
1. Choisir μ₁ uniformément au hasard parmi les points
2. Pour j = 2 à k :
   - Choisir μj avec probabilité ∝ D(x)² où D(x) est la distance au centroïde le plus proche

### A2.1.3 Convergence et critères d'arrêt

**Inertie (within-cluster sum of squares) :**
```math
J = \sum_{j=1}^k \sum_{i \in C_j} \|\mathbf{x}^{(i)} - \mu_j\|^2
```

**Critères d'arrêt :**
- Inertie < seuil
- Nombre maximum d'itérations atteint
- Aucun changement d'assignation

---

## A2.2 Clustering spectral

### A2.2.1 Construction de la matrice de similarité

**Matrice d'adjacence W :**
```math
W_{ij} = \exp\left(-\frac{\|\mathbf{x}_i - \mathbf{x}_j\|^2}{2\sigma^2}\right)
```

**Matrice laplacienne L :**
```math
L = D - W
```

Où D est la matrice diagonale avec D_{ii} = Σ_j W_{ij}.

### A2.2.2 Décomposition spectrale

**Problème de valeur propre :**
```math
L\mathbf{v} = \lambda \mathbf{v}
```

**Matrice laplacienne normalisée :**
```math
L_{sym} = D^{-1/2} L D^{-1/2}
```

```math
L_{rw} = D^{-1} L
```

### A2.2.3 Algorithme spectral

1. Construire la matrice de similarité W
2. Calculer la matrice laplacienne L
3. Résoudre le problème de valeur propre
4. Utiliser les k vecteurs propres comme nouvelles coordonnées
5. Appliquer K-Means sur les nouvelles coordonnées

---

## A2.3 DBSCAN (Density-Based Spatial Clustering)

### A2.3.1 Définition des concepts

**Voisinage ε :**
```math
N_{\epsilon}(p) = \{q \in D \mid \text{dist}(p, q) \leq \epsilon\}
```

**Point central :**
Un point p est central si |N_ε(p)| ≥ MinPts

**Densité directement accessible :**
p est directement accessible depuis q si q est central et p ∈ N_ε(q)

### A2.3.2 Algorithme DBSCAN

1. Pour chaque point p dans le dataset :
   - Si p est visité, continuer
   - Sinon, marquer p comme visité
   - Si |N_ε(p)| < MinPts, marquer p comme bruit
   - Sinon, créer un nouveau cluster avec p
   - Ajouter tous les points densité-accessibles à ce cluster

---

## A2.4 Analyse en composantes principales (ACP)

### A2.4.1 Décomposition SVD

**Décomposition en valeurs singulières :**
```math
\mathbf{X} = \mathbf{U} \mathbf{\Sigma} \mathbf{V}^T
```

**Composantes principales :**
```math
\mathbf{Z} = \mathbf{X} \mathbf{V}
```

### A2.4.2 Variance expliquée

```math
\text{Variance expliquée}_k = \frac{\sum_{i=1}^k \sigma_i^2}{\sum_{j=1}^n \sigma_j^2}
```

---

## A2.5 Histogramme et statistiques

### A2.5.1 Histogramme 3D

**Histogramme RGB :**
```math
H(r,g,b) = \sum_{pixels} \delta(r - R_p) \delta(g - G_p) \delta(b - B_p)
```

**Normalisation :**
```math
H_{\text{norm}}(r,g,b) = \frac{H(r,g,b)}{\sum_{r,g,b} H(r,g,b)}
```

### A2.5.2 Moments statistiques

**Moments d'ordre n :**
```math
\mu_n = E[(X - \mu)^n] = \frac{1}{N} \sum_{i=1}^N (x_i - \bar{x})^n
```

**Moments centrés :**
```math
m_n = \frac{1}{N} \sum_{i=1}^N (x_i - \bar{x})^n
```

**Moments standardisés :**
```math
\tilde{\mu}_n = \frac{m_n}{\sigma^n}
```

---

## A2.6 Matrices de confusion et métriques

### A2.6.1 Matrice de confusion

```math
\begin{bmatrix}
TP & FP \\
FN & TN
\end{bmatrix}
```

**Précision :**
```math
\text{Precision} = \frac{TP}{TP + FP}
```

**Rappel :**
```math
\text{Recall} = \frac{TP}{TP + FN}
```

**F1-Score :**
```math
F1 = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}
```

### A2.6.2 Indice de Rand ajusté

```math
ARI = \frac{RI - E[RI]}{\max(RI) - E[RI]}
```

Où RI est l'indice de Rand :

```math
RI = \frac{TP + TN}{TP + FP + FN + TN}
```

---

## A2.7 Transformée de Fourier et analyse spectrale

### A2.7.1 Transformée de Fourier discrète 2D

```math
F(u,v) = \sum_{x=0}^{M-1} \sum_{y=0}^{N-1} f(x,y) e^{-j2\pi (ux/M + vy/N)}
```

**Transformée inverse :**
```math
f(x,y) = \frac{1}{MN} \sum_{u=0}^{M-1} \sum_{v=0}^{N-1} F(u,v) e^{j2\pi (ux/M + vy/N)}
```

### A2.7.2 Analyse spectrale pour les couleurs

**Centroid spectral :**
```math
\text{Centroid} = \frac{\sum_{k=1}^N k \cdot |X(k)|}{\sum_{k=1}^N |X(k)|}
```

**Rolloff spectral :**
```math
\text{Rolloff} = \min\{k \mid \sum_{i=1}^k |X(i)| \geq 0.85 \sum_{i=1}^N |X(i)|\}
```

---

## A2.8 Optimisation et recherche

### A2.8.1 Descente de gradient

**Mise à jour des paramètres :**
```math
\theta_{t+1} = \theta_t - \alpha \nabla J(\theta_t)
```

**Gradient pour la régression :**
```math
\nabla J(\theta) = \frac{2}{m} \sum_{i=1}^m (h_\theta(x^{(i)}) - y^{(i)}) x^{(i)}
```

### A2.8.2 Algorithmes génétiques

**Sélection :**
```math
P(\text{sélection}) \propto \text{fitness}(individu)
```

**Croisement :**
```math
\text{enfant}_i = \alpha \cdot \text{parent1}_i + (1-\alpha) \cdot \text{parent2}_i
```

**Mutation :**
```math
\text{enfant}_i = \text{enfant}_i + \mathcal{N}(0, \sigma^2)
```

---

## A2.9 Géométrie et distances

### A2.9.1 Distances colorimétriques

**Distance euclidienne RGB :**
```math
d_{RGB} = \sqrt{(R_2 - R_1)^2 + (G_2 - G_1)^2 + (B_2 - B_1)^2}
```

**Distance ΔE LAB :**
```math
d_{LAB} = \sqrt{(L_2 - L_1)^2 + (a_2 - a_1)^2 + (b_2 - b_1)^2}
```

**Distance ΔE 2000 :**
Formule complexe impliquant des corrections non linéaires.

### A2.9.2 Intersection sur union (IoU)

```math
\text{IoU} = \frac{|A \cap B|}{|A \cup B|} = \frac{|A \cap B|}{|A| + |B| - |A \cap B|}
```

---

## A2.10 Réseaux de neurones convolutifs

### A2.10.1 Convolution 2D

```math
(I * K)(i,j) = \sum_{m=0}^{k_h-1} \sum_{n=0}^{k_w-1} I(i+m, j+n) \cdot K(m,n)
```

### A2.10.2 Pooling

**Max pooling :**
```math
P(i,j) = \max_{m,n \in \text{fenêtre}} I(i+m, j+n)
```

**Average pooling :**
```math
P(i,j) = \frac{1}{k_h \cdot k_w} \sum_{m,n \in \text{fenêtre}} I(i+m, j+n)
```

### A2.10.3 Fonctions d'activation

**ReLU :**
```math
f(x) = \max(0, x)
```

**Sigmoid :**
```math
f(x) = \frac{1}{1 + e^{-x}}
```

**Tanh :**
```math
f(x) = \frac{e^x - e^{-x}}{e^x + e^{-x}}
```

---

## A2.11 Probabilités et statistiques

### A2.11.1 Distribution normale

```math
f(x) = \frac{1}{\sigma \sqrt{2\pi}} e^{-\frac{1}{2} \left(\frac{x - \mu}{\sigma}\right)^2}
```

### A2.11.2 Test du χ²

```math
\chi^2 = \sum \frac{(O_i - E_i)^2}{E_i}
```

Où O_i sont les observations et E_i les attentes.

### A2.11.3 Test de Kolmogorov-Smirnov

```math
D = \sup_x |F_n(x) - F(x)|
```

---

## A2.12 Annexe : Complexité algorithmique

### A2.12.1 Complexité des algorithmes

| Algorithme | Complexité temporelle | Complexité spatiale |
|------------|----------------------|-------------------|
| K-Means | O(n × k × d × i) | O(n × d) |
| Clustering spectral | O(n³) | O(n²) |
| DBSCAN | O(n log n) | O(n) |
| ACP | O(min(n² × d, n × d²)) | O(n × d) |
| FFT 2D | O(n log n) | O(n) |

---

*« Les mathématiques révèlent la beauté cachée des algorithmes colorimétriques. »* - Citation technique
