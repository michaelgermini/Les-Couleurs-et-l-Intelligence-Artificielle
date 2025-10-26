# 📘 Chapitre 7 : L'analyse d'image par réseaux de neurones convolutifs

## Introduction

Les réseaux de neurones convolutifs (CNN) ont révolutionné la vision par ordinateur. Mais comment traitent-ils spécifiquement les couleurs ? Comment ces architectures apprennent à extraire et utiliser l'information colorimétrique ?

Dans ce chapitre, nous plongerons dans les mécanismes des CNN et comprendrons leur approche unique du traitement des couleurs.

---

## 7.1 Architecture des CNN : Principes fondamentaux

### 7.1.1 Convolution : Extraction de caractéristiques

**Principe de base :**
```python
# Convolution 2D simplifiée
def convolution2d(image, kernel):
    """
    Applique une convolution 2D
    """
    h, w = image.shape
    kh, kw = kernel.shape

    # Padding pour maintenir les dimensions
    pad_h, pad_w = kh//2, kw//2
    padded = np.pad(image, ((pad_h, pad_h), (pad_w, pad_w)))

    # Convolution
    result = np.zeros((h, w))
    for i in range(h):
        for j in range(w):
            region = padded[i:i+kh, j:j+kw]
            result[i, j] = np.sum(region * kernel)

    return result
```

**Kernels pour la couleur :**
- **Détection de bords** : Sobel, Prewitt
- **Filtres gaussiens** : lissage préservant les structures
- **Filtres de Gabor** : textures et orientations

### 7.1.2 Couches de convolution successives

**Hiérarchie des caractéristiques :**
1. **Couche 1** : Bords, gradients, textures simples
2. **Couche 2** : Motifs, coins, intersections
3. **Couche 3** : Objets simples, formes basiques
4. **Couches profondes** : Objets complexes, concepts abstraits

```python
# Architecture CNN typique
cnn_architecture = {
    'conv1': {'filters': 32, 'kernel': (3,3), 'activation': 'relu'},
    'pool1': {'type': 'max', 'size': (2,2)},
    'conv2': {'filters': 64, 'kernel': (3,3), 'activation': 'relu'},
    'pool2': {'type': 'max', 'size': (2,2)},
    'conv3': {'filters': 128, 'kernel': (3,3), 'activation': 'relu'},
    'flatten': {},
    'dense1': {'units': 512, 'activation': 'relu'},
    'dense2': {'units': 10, 'activation': 'softmax'}
}
```

### 7.1.3 Traitement multi-canal

**Entrée RGB :**
- 3 canaux d'entrée (R, G, B)
- Convolution appliquée à chaque canal
- Fusion des caractéristiques dans les couches profondes

```python
# Convolution sur image RGB
def conv_rgb(image_rgb, kernel):
    """
    Convolution séparée sur chaque canal RGB
    """
    result = np.zeros_like(image_rgb)

    for canal in range(3):
        result[:,:,canal] = convolution2d(image_rgb[:,:,canal], kernel)

    return result
```

💡 **Conseil** : Les CNN apprennent automatiquement les filtres optimaux pour chaque canal !

---

## 7.2 Représentations apprises des couleurs

### 7.2.1 Visualisation des filtres

**Analyse des kernels :**
```python
def visualiser_filtres(model, couche='conv2d'):
    """
    Visualise les filtres appris par le CNN
    """
    # Extraction des poids
    weights = model.get_weights()
    filters = weights[0]  # Premier couche conv

    # Normalisation pour visualisation
    filters = (filters - filters.min()) / (filters.max() - filters.min())

    # Affichage
    fig, axes = plt.subplots(4, 8, figsize=(12, 6))
    for i, ax in enumerate(axes.flat):
        if i < filters.shape[3]:
            ax.imshow(filters[:,:,0,i], cmap='gray')
            ax.axis('off')
    plt.tight_layout()
```

**Types de filtres observés :**
- **Détection de couleur** : filtres sensibles à des teintes spécifiques
- **Contraste** : filtres de type dérivée
- **Texture** : filtres de type Gabor
- **Mouvement** : filtres temporels

### 7.2.2 Cartes de caractéristiques

**Feature maps :**
```python
def visualiser_feature_maps(model, image, couche='conv2d_1'):
    """
    Visualise les cartes de caractéristiques
    """
    from tensorflow.keras.models import Model

    # Modèle intermédiaire
    intermediate_model = Model(inputs=model.input,
                              outputs=model.get_layer(couche).output)

    # Prédiction
    feature_maps = intermediate_model.predict(image[None, ...])

    # Affichage
    n_maps = feature_maps.shape[-1]
    fig, axes = plt.subplots(4, 8, figsize=(12, 6))

    for i, ax in enumerate(axes.flat):
        if i < n_maps:
            ax.imshow(feature_maps[0,:,:,i], cmap='viridis')
            ax.axis('off')
    plt.tight_layout()
```

**Interprétation :**
- Certaines cartes répondent aux couleurs dominantes
- D'autres détectent les transitions colorimétriques
- Les cartes profondes codent des concepts sémantiques

### 7.2.3 Invariance apprise

**Invariance à l'éclairage :**
- Normalisation automatique des variations lumineuses
- Adaptation aux changements de balance des blancs
- Robustesse aux conditions d'acquisition

**Invariance géométrique :**
- Pooling max pour l'invariance à la translation
- Data augmentation pour la rotation, échelle
- Couches de pooling pour la robustesse

---

## 7.3 Réseaux spécialisés couleur

### 7.3.1 Architectures dédiées

**ColorNet :**
```python
# Architecture spécialisée couleur
def build_colornnet(input_shape=(224, 224, 3)):
    model = Sequential([
        # Extraction de caractéristiques couleur
        Conv2D(64, (3,3), activation='relu', input_shape=input_shape),
        BatchNormalization(),
        MaxPooling2D((2,2)),

        # Branches spécialisées
        Conv2D(128, (1,1), activation='relu'),  # Filtre 1x1 pour teinte
        Conv2D(128, (3,3), activation='relu'),  # Filtre 3x3 pour texture
        Conv2D(128, (5,5), activation='relu'),  # Filtre 5x5 pour motifs

        # Fusion
        Concatenate(),
        GlobalAveragePooling2D(),

        # Classification
        Dense(256, activation='relu'),
        Dropout(0.5),
        Dense(n_classes, activation='softmax')
    ])
    return model
```

**ColorStream :**
- Traitement parallèle des canaux
- Fusion adaptative des informations
- Attention mechanism pour l'importance relative

### 7.3.2 Attention colorimétrique

**Mécanismes d'attention :**
```python
class ColorAttention(Layer):
    def __init__(self, **kwargs):
        super(ColorAttention, self).__init__(**kwargs)

    def build(self, input_shape):
        self.kernel = self.add_weight(name='kernel',
                                    shape=(3, 3, input_shape[-1]),
                                    initializer='uniform',
                                    trainable=True)
        super(ColorAttention, self).build(input_shape)

    def call(self, x):
        # Calcul de l'attention par canal
        attention = tf.reduce_mean(x, axis=[1, 2])  # Moyenne spatiale
        attention = tf.nn.softmax(attention, axis=-1)  # Normalisation

        # Application de l'attention
        x_weighted = x * tf.expand_dims(tf.expand_dims(attention, 1), 1)

        return x_weighted
```

### 7.3.3 Transfer Learning colorimétrique

**Fine-tuning pour la couleur :**
```python
def fine_tune_pour_couleur(base_model, n_classes):
    """
    Adapt un modèle pré-entraîné pour la classification couleur
    """
    # Suppression des couches finales
    base_model = Model(inputs=base_model.input,
                      outputs=base_model.layers[-2].output)

    # Nouvelles couches spécialisées
    x = base_model.output
    x = GlobalAveragePooling2D()(x)

    # Couches couleur-spécialisées
    x = Dense(512, activation='relu')(x)
    x = Dropout(0.3)(x)
    x = Dense(256, activation='relu')(x)

    # Sortie couleur
    predictions = Dense(n_classes, activation='softmax')(x)

    model = Model(inputs=base_model.input, outputs=predictions)

    # Gel des couches de base
    for layer in base_model.layers:
        layer.trainable = False

    return model
```

---

## 7.4 Classification et segmentation colorimétrique

### 7.4.1 Classification d'images par couleur

**Dataset de couleurs :**
```python
# Préparation des données couleur
def prepare_color_dataset(images, labels):
    """
    Prépare un dataset pour la classification par couleur
    """
    # Extraction des caractéristiques couleur
    features = []

    for img in images:
        # Histogramme
        hist = cv2.calcHist([img], [0,1,2], None, [8,8,8], [0,256,0,256,0,256])
        hist = cv2.normalize(hist, hist).flatten()

        # Moments couleur
        moments = []
        for canal in range(3):
            mean = np.mean(img[:,:,canal])
            std = np.std(img[:,:,canal])
            moments.extend([mean, std])

        # Concaténation
        feature_vector = np.concatenate([hist, moments])
        features.append(feature_vector)

    return np.array(features), labels
```

**Entraînement :**
```python
from sklearn.ensemble import RandomForestClassifier

# Classification avec Random Forest
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(features_train, labels_train)

# Prédiction
predictions = clf.predict(features_test)
accuracy = accuracy_score(labels_test, predictions)
```

### 7.4.2 Segmentation sémantique couleur

**U-Net pour la couleur :**
```python
def build_color_unet(input_size=(256, 256, 3)):
    """
    U-Net spécialisé pour la segmentation couleur
    """
    inputs = Input(input_size)

    # Encoder
    c1 = Conv2D(64, (3,3), activation='relu', padding='same')(inputs)
    c1 = Conv2D(64, (3,3), activation='relu', padding='same')(c1)
    p1 = MaxPooling2D((2,2))(c1)

    c2 = Conv2D(128, (3,3), activation='relu', padding='same')(p1)
    c2 = Conv2D(128, (3,3), activation='relu', padding='same')(c2)
    p2 = MaxPooling2D((2,2))(c2)

    # Bottleneck
    c3 = Conv2D(256, (3,3), activation='relu', padding='same')(p2)
    c3 = Conv2D(256, (3,3), activation='relu', padding='same')(c3)

    # Decoder
    u1 = UpSampling2D((2,2))(c3)
    u1 = concatenate([u1, c2])
    c4 = Conv2D(128, (3,3), activation='relu', padding='same')(u1)
    c4 = Conv2D(128, (3,3), activation='relu', padding='same')(c4)

    u2 = UpSampling2D((2,2))(c4)
    u2 = concatenate([u2, c1])
    c5 = Conv2D(64, (3,3), activation='relu', padding='same')(u2)
    c5 = Conv2D(64, (3,3), activation='relu', padding='same')(c5)

    # Sortie couleur (RGB)
    outputs = Conv2D(3, (1,1), activation='sigmoid')(c5)

    model = Model(inputs=[inputs], outputs=[outputs])
    return model
```

### 7.4.3 Détection d'objets par couleur

**YOLO avec attention couleur :**
```python
def yolo_color_detection(image, color_target):
    """
    Détection d'objets basée sur la couleur avec YOLO
    """
    # Prédictions YOLO
    boxes, scores, classes = yolo_model.predict(image)

    # Filtrage par couleur
    detections_colorees = []

    for box, score, classe in zip(boxes, scores, classes):
        # Extraction région
        region = extract_region(image, box)

        # Analyse couleur
        couleur_dominante = get_dominant_color(region)

        # Distance couleur
        distance = color_distance(couleur_dominante, color_target)

        if distance < seuil_similarite:
            detections_colorees.append((box, score, classe))

    return detections_colorees
```

---

## 7.5 Métriques et évaluation

### 7.5.1 Métriques colorimétriques

**Erreur quadratique moyenne (MSE) :**
```python
def mse_color(image1, image2):
    """
    Calcule l'erreur quadratique moyenne entre deux images couleur
    """
    return np.mean((image1.astype(float) - image2.astype(float)) ** 2)
```

**Erreur de couleur perceptuelle (Delta E) :**
```python
def delta_e_cie2000(lab1, lab2):
    """
    Calcule la différence de couleur perceptuelle CIEDE2000
    """
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    # Facteurs de correction
    kL = kC = kH = 1.0

    # Calculs selon la formule CIEDE2000
    # (implémentation complète disponible dans colorspacious)

    return delta_e
```

### 7.5.2 Évaluation de performance

**Accuracy par classe de couleur :**
```python
def accuracy_par_couleur(predictions, ground_truth, classes_couleur):
    """
    Évalue la précision par classe de couleur
    """
    accuracies = {}

    for classe in classes_couleur:
        # Masque pour cette classe
        mask = (ground_truth == classe)

        if np.sum(mask) > 0:
            accuracy_classe = np.mean(predictions[mask] == ground_truth[mask])
            accuracies[classe] = accuracy_classe

    return accuracies
```

**Matrice de confusion colorimétrique :**
```python
from sklearn.metrics import confusion_matrix
import seaborn as sns

def plot_confusion_matrix_color(y_true, y_pred, classes):
    """
    Visualise la matrice de confusion pour la classification couleur
    """
    cm = confusion_matrix(y_true, y_pred)

    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=classes, yticklabels=classes)
    plt.title('Matrice de Confusion - Classification Couleur')
    plt.ylabel('Vraie classe')
    plt.xlabel('Classe prédite')
    plt.tight_layout()
```

---

## 7.6 Applications avancées

### 7.6.1 Style transfer colorimétrique

**Neural Style Transfer :**
```python
def color_style_transfer(content_image, style_image):
    """
    Transfert de style colorimétrique avec CNN
    """
    # Extraction des caractéristiques
    content_features = get_features(content_image, model)
    style_features = get_features(style_image, model)

    # Optimisation pour matcher le style couleur
    input_image = content_image.copy()

    for iteration in range(n_iterations):
        # Calcul de la loss
        input_features = get_features(input_image, model)
        content_loss = content_loss_fn(content_features, input_features)
        style_loss = style_loss_fn(style_features, input_features)

        # Backpropagation
        loss = content_loss + alpha * style_loss
        gradients = compute_gradients(loss, input_image)

        # Mise à jour
        input_image += learning_rate * gradients

    return input_image
```

### 7.6.2 Génération d'images couleur

**GAN pour couleurs :**
```python
def build_color_gan():
    """
    GAN spécialisé pour la génération de couleurs
    """
    # Générateur
    generator = Sequential([
        Dense(256, input_dim=latent_dim),
        LeakyReLU(alpha=0.2),
        BatchNormalization(),

        Dense(512),
        LeakyReLU(alpha=0.2),
        BatchNormalization(),

        Dense(3, activation='tanh')  # RGB normalisé -1,1
    ])

    # Discriminateur
    discriminator = Sequential([
        Dense(512, input_dim=3),
        LeakyReLU(alpha=0.2),
        Dropout(0.3),

        Dense(256),
        LeakyReLU(alpha=0.2),
        Dropout(0.3),

        Dense(1, activation='sigmoid')
    ])

    return generator, discriminator
```

---

## 7.7 Synthèse du chapitre

### Points clés à retenir

1. **Convolution** : extraction hiérarchique de caractéristiques
2. **Représentations apprises** : filtres spécialisés couleur
3. **Architectures dédiées** : CNN spécialisés pour la couleur
4. **Applications** : classification, segmentation, génération
5. **Évaluation** : métriques perceptuelles et techniques

### Exercice pratique

Implémentez un petit CNN pour classifier des images selon leur couleur dominante :
1. Préparez un dataset simple (rouge, bleu, vert)
2. Construisez un CNN avec 2-3 couches convolutives
3. Entraînez et évaluez les performances
4. Visualisez les filtres appris

### Questions de réflexion

- Comment les CNN apprennent-ils la sémantique des couleurs ?
- Quelles améliorations pour la robustesse colorimétrique ?
- Comment combiner CNN et modèles traditionnels ?

### Prochain chapitre

Maintenant que nous maîtrisons l'analyse d'image par CNN, explorons la **colorimétrie computationnelle et le clustering chromatique**.

---

## 📚 Références et lectures complémentaires

- **Deep Learning for Computer Vision** de Adrian Rosebrock
- **Computer Vision: Algorithms and Applications** de Richard Szeliski
- **Neural Networks and Deep Learning** de Michael Nielsen
- Papers sur arXiv : "Color in Computer Vision"

---

*« Les réseaux de neurones voient les couleurs comme des motifs mathématiques. »* - Observation technique
