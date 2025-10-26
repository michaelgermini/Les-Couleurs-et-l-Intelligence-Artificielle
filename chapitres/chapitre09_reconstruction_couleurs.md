# 📘 Chapitre 9 : La reconstruction de couleurs perdues (IA et restauration d'images)

## Introduction

La reconstruction de couleurs perdues est l'un des défis les plus fascinants de la vision par ordinateur. Que ce soit pour restaurer des photographies anciennes, coloriser des films en noir et blanc, ou corriger des images endommagées, l'IA excelle dans cette tâche.

Dans ce chapitre, nous explorerons les techniques d'IA pour reconstruire l'information colorimétrique manquante et leurs applications pratiques.

---

## 9.1 Problèmes de couleurs perdues

### 9.1.1 Types de dégradation colorimétrique

**Photographies historiques :**
- Images en noir et blanc (panchromatiques)
- Films muets colorisés à la main
- Dégradation chimique des colorants
- Fade due au temps et à la lumière

**Images numériques corrompues :**
- Compression JPEG avec perte
- Artefacts de transmission
- Capteurs défaillants
- Images sous-exposées/sur-exposées

**Conversions accidentelles :**
- Erreurs de balance des blancs
- Conversion erronée d'espaces colorimétriques
- Perte de canaux (R, G, ou B)

```python
# Simulation de dégradation
def simulate_color_degradation(image, degradation_type='grayscale'):
    """
    Simule différents types de dégradation colorimétrique
    """
    if degradation_type == 'grayscale':
        return cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    elif degradation_type == 'sepia':
        # Filtre sépia
        sepia_filter = np.array([[0.393, 0.769, 0.189],
                               [0.349, 0.686, 0.168],
                               [0.272, 0.534, 0.131]])
        return cv2.transform(image, sepia_filter)
    elif degradation_type == 'channel_loss':
        # Perte d'un canal aléatoire
        channel = np.random.choice([0, 1, 2])
        degraded = image.copy()
        degraded[:,:,channel] = 0
        return degraded
```

### 9.1.2 Défis de la reconstruction

**Ambiguïté fondamentale :**
- Une infinité de couleurs peuvent produire le même gris
- Contexte sémantique nécessaire
- Illumination et conditions d'observation inconnues

**Contraintes techniques :**
- Manque d'information spectrale
- Bruit et artefacts dans les données
- Résolution spatiale limitée
- Calibration historique incertaine

💡 **Conseil** : La reconstruction couleur est un problème mal posé qui nécessite des hypothèses et des connaissances a priori !

---

## 9.2 Méthodes traditionnelles de colorisation

### 9.2.1 Colorisation manuelle

**Processus historique :**
- Peintres spécialisés (coloristes)
- Application couche par couche
- Respect des conventions de l'époque
- Coût élevé et temps intensif

**Colorisation semi-automatique :**
```python
def manual_colorization(image, color_strokes):
    """
    Colorisation avec indications manuelles (strokes)
    """
    # Image en niveaux de gris
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # Propagation des couleurs depuis les strokes
    colorized = np.zeros_like(image)

    for stroke in color_strokes:
        mask, color = stroke['mask'], stroke['color']

        # Propagation par diffusion
        for i in range(image.shape[0]):
            for j in range(image.shape[1]):
                if mask[i,j] > 0:
                    # Distance pondérée
                    weight = np.exp(-distance_to_stroke(i,j,stroke))
                    colorized[i,j] = colorized[i,j] * (1-weight) + color * weight

    return colorized
```

### 9.2.2 Méthodes basées luminance

**Hypothèse de luminance :**
- Pixels de luminance similaire → couleurs similaires
- Propagation par similarité d'intensité
- Efficace pour les textures uniformes

```python
def luminance_based_colorization(gray_image, reference_color_image):
    """
    Colorisation basée sur la correspondance de luminance
    """
    # Extraction des caractéristiques de luminance
    gray_features = extract_luminance_features(gray_image)
    color_features = extract_luminance_features(
        cv2.cvtColor(reference_color_image, cv2.COLOR_RGB2GRAY)
    )

    # Correspondance par plus proche voisin
    colorized = np.zeros((*gray_image.shape, 3))

    for i in range(gray_image.shape[0]):
        for j in range(gray_image.shape[1]):
            # Trouver la correspondance la plus proche
            best_match = find_best_luminance_match(
                gray_features[i,j], color_features
            )

            colorized[i,j] = reference_color_image[best_match]
```

---

## 9.3 Réseaux de neurones pour la colorisation

### 9.3.1 Architectures CNN spécialisées

**Autoencodeurs pour colorisation :**
```python
def build_colorization_autoencoder(input_shape=(256, 256, 1)):
    """
    Autoencodeur pour la colorisation automatique
    """
    # Encodeur
    inputs = Input(shape=input_shape)

    x = Conv2D(64, (3,3), activation='relu', padding='same')(inputs)
    x = MaxPooling2D((2,2))(x)
    x = BatchNormalization()(x)

    x = Conv2D(128, (3,3), activation='relu', padding='same')(x)
    x = MaxPooling2D((2,2))(x)
    x = BatchNormalization()(x)

    x = Conv2D(256, (3,3), activation='relu', padding='same')(x)
    x = MaxPooling2D((2,2))(x)
    x = BatchNormalization()(x)

    # Bottleneck
    x = Conv2D(512, (3,3), activation='relu', padding='same')(x)

    # Décodeur
    x = UpSampling2D((2,2))(x)
    x = Conv2D(256, (3,3), activation='relu', padding='same')(x)
    x = BatchNormalization()(x)

    x = UpSampling2D((2,2))(x)
    x = Conv2D(128, (3,3), activation='relu', padding='same')(x)
    x = BatchNormalization()(x)

    x = UpSampling2D((2,2))(x)
    x = Conv2D(64, (3,3), activation='relu', padding='same')(x)

    # Sortie couleur
    outputs = Conv2D(3, (3,3), activation='tanh', padding='same')(x)

    model = Model(inputs=inputs, outputs=outputs)
    return model
```

### 9.3.2 GANs pour colorisation réaliste

**Architecture GAN :**
```python
def build_colorization_gan():
    """
    GAN pour colorisation réaliste
    """
    # Générateur
    generator = build_colorization_autoencoder()

    # Discriminateur
    discriminator = Sequential([
        Conv2D(64, (3,3), strides=(2,2), padding='same', input_shape=(256,256,3)),
        LeakyReLU(alpha=0.2),

        Conv2D(128, (3,3), strides=(2,2), padding='same'),
        BatchNormalization(),
        LeakyReLU(alpha=0.2),

        Conv2D(256, (3,3), strides=(2,2), padding='same'),
        BatchNormalization(),
        LeakyReLU(alpha=0.2),

        Flatten(),
        Dense(1, activation='sigmoid')
    ])

    return generator, discriminator
```

**Fonction de perte :**
```python
def colorization_loss(y_true, y_pred):
    """
    Loss spécialisée pour la colorisation
    """
    # Loss de reconstruction
    reconstruction_loss = K.mean(K.abs(y_true - y_pred))

    # Loss de classification du discriminateur
    discriminator_loss = binary_crossentropy(K.ones_like(discriminator(y_pred)),
                                           discriminator(y_pred))

    # Loss de régularisation spatiale
    spatial_loss = total_variation_loss(y_pred)

    return reconstruction_loss + 0.1 * discriminator_loss + 0.01 * spatial_loss
```

### 9.3.3 Attention mechanisms

**Colorization avec attention :**
```python
class ColorAttention(Layer):
    def __init__(self, **kwargs):
        super(ColorAttention, self).__init__(**kwargs)

    def build(self, input_shape):
        self.W_q = self.add_weight(name='W_q',
                                 shape=(input_shape[-1], input_shape[-1]),
                                 initializer='uniform', trainable=True)
        self.W_k = self.add_weight(name='W_k',
                                 shape=(input_shape[-1], input_shape[-1]),
                                 initializer='uniform', trainable=True)
        super(ColorAttention, self).build(input_shape)

    def call(self, x):
        # Calcul de l'attention
        Q = K.dot(x, self.W_q)
        K = K.dot(x, self.W_k)
        V = x

        # Attention scores
        attention_scores = K.batch_dot(Q, K, axes=[2, 2])
        attention_scores = attention_scores / K.sqrt(K.int_shape(x)[-1])

        # Softmax
        attention_weights = K.softmax(attention_scores, axis=1)

        # Application
        output = K.batch_dot(attention_weights, V)

        return output
```

---

## 9.4 Transfer learning et fine-tuning

### 9.4.1 Utilisation de modèles pré-entraînés

**VGG16 pour extraction de caractéristiques :**
```python
from tensorflow.keras.applications import VGG16

def extract_vgg_features(image):
    """
    Extrait les caractéristiques VGG pour la colorisation
    """
    # Prétraitement
    img = preprocess_input(image)

    # Extraction des caractéristiques des couches intermédiaires
    layer_outputs = [layer.output for layer in vgg_model.layers[1:15]]
    activation_model = Model(inputs=vgg_model.input, outputs=layer_outputs)

    activations = activation_model.predict(img[None, ...])

    return activations
```

**Fusion de caractéristiques :**
```python
def fuse_features_for_colorization(gray_features, color_hints=None):
    """
    Fusion des caractéristiques pour la prédiction de couleur
    """
    # Caractéristiques de bas niveau (bords, textures)
    low_level = gray_features[0]

    # Caractéristiques de haut niveau (objets, scènes)
    high_level = gray_features[-1]

    # Fusion
    fused = concatenate([low_level, high_level])

    # Prédiction couleur
    color_prediction = Conv2D(256, (1,1), activation='relu')(fused)
    color_prediction = Conv2D(128, (1,1), activation='relu')(color_prediction)
    color_prediction = Conv2D(3, (1,1), activation='tanh')(color_prediction)

    return color_prediction
```

### 9.4.2 Domain adaptation

**Adaptation de domaine :**
```python
def domain_adaptation_colorization(source_domain, target_domain):
    """
    Adaptation de domaine pour la colorisation
    """
    # Extraction des statistiques de domaine
    source_stats = compute_color_statistics(source_domain)
    target_stats = compute_color_statistics(target_domain)

    # Alignement des distributions
    adapted_model = adapt_model_weights(model, source_stats, target_stats)

    return adapted_model
```

---

## 9.5 Applications spécialisées

### 9.5.1 Colorisation de vidéos

**Stabilité temporelle :**
```python
def video_colorization_consistency(frames, optical_flow):
    """
    Assure la cohérence temporelle dans la colorisation vidéo
    """
    colorized_frames = []

    for i, frame in enumerate(frames):
        # Colorisation du frame
        colorized = colorize_frame(frame)

        if i > 0:
            # Correction par flot optique
            flow = optical_flow[i-1]
            colorized = temporal_consistency_correction(colorized,
                                                       colorized_frames[-1],
                                                       flow)

        colorized_frames.append(colorized)

    return colorized_frames
```

### 9.5.2 Restauration de photographies historiques

**Calibration historique :**
```python
def historical_photo_restoration(image, era='1900s'):
    """
    Restauration spécialisée pour les photographies historiques
    """
    # Calibration selon l'ère
    era_calibration = {
        '1900s': {'gamma': 1.8, 'saturation': 0.7, 'temperature': 4500},
        '1920s': {'gamma': 2.0, 'saturation': 0.8, 'temperature': 4800},
        '1950s': {'gamma': 2.2, 'saturation': 0.9, 'temperature': 5200}
    }

    # Prétraitement
    restored = preprocess_historical(image, era_calibration[era])

    # Colorisation IA
    colorized = historical_colorization_model.predict(restored)

    # Post-traitement
    final = postprocess_historical(colorized, era_calibration[era])

    return final
```

### 9.5.3 Correction automatique

**Auto-correction colorimétrique :**
```python
def automatic_color_correction(image):
    """
    Correction automatique des couleurs avec IA
    """
    # Analyse de l'image
    analysis = analyze_color_balance(image)

    # Détection des problèmes
    problems = detect_color_issues(analysis)

    # Correction spécialisée
    if 'underexposed' in problems:
        corrected = enhance_exposure(image)
    elif 'color_cast' in problems:
        corrected = remove_color_cast(image)
    elif 'washed_out' in problems:
        corrected = enhance_saturation(image)

    return corrected
```

---

## 9.6 Évaluation et métriques

### 9.6.1 Métriques de qualité de reconstruction

**PSNR et SSIM :**
```python
def evaluate_colorization_quality(original, colorized):
    """
    Évalue la qualité de la colorisation
    """
    # Conversion en LAB pour évaluation perceptuelle
    original_lab = cv2.cvtColor(original, cv2.COLOR_RGB2LAB)
    colorized_lab = cv2.cvtColor(colorized, cv2.COLOR_RGB2LAB)

    # PSNR
    mse = np.mean((original_lab.astype(float) - colorized_lab.astype(float)) ** 2)
    psnr = 20 * np.log10(255 / np.sqrt(mse)) if mse > 0 else float('inf')

    # SSIM
    from skimage.metrics import structural_similarity as ssim
    ssim_value = ssim(original, colorized, multichannel=True)

    # ΔE perceptuel
    delta_e_values = []
    for i in range(min(1000, original.shape[0] * original.shape[1])):
        y, x = i // original.shape[1], i % original.shape[1]
        delta_e = delta_e_2000(original_lab[y,x], colorized_lab[y,x])
        delta_e_values.append(delta_e)

    return {
        'PSNR': psnr,
        'SSIM': ssim_value,
        'Delta_E_mean': np.mean(delta_e_values),
        'Delta_E_std': np.std(delta_e_values)
    }
```

### 9.6.2 Tests utilisateurs

**Évaluation subjective :**
```python
def user_study_colorization(models, test_images):
    """
    Étude utilisateur pour évaluer la colorisation
    """
    results = []

    for model_name, model in models.items():
        model_scores = []

        for image in test_images:
            # Colorisation
            colorized = model.predict(image)

            # Affichage et collecte des scores
            # (Interface utilisateur pour notation)

            # Scores : réalisme, fidélité, préférence
            scores = collect_user_scores()
            model_scores.append(scores)

        results.append({
            'model': model_name,
            'mean_realism': np.mean([s['realism'] for s in model_scores]),
            'mean_fidelity': np.mean([s['fidelity'] for s in model_scores]),
            'preference_rate': np.mean([s['preference'] for s in model_scores])
        })

    return results
```

### 9.6.3 Robustesse et généralisation

**Tests de robustesse :**
```python
def robustness_testing(colorization_model):
    """
    Teste la robustesse du modèle de colorisation
    """
    test_conditions = [
        'low_light', 'overexposed', 'noisy', 'blurred',
        'historical', 'artistic', 'medical', 'satellite'
    ]

    results = {}

    for condition in test_conditions:
        # Génération du dataset de test
        test_images = generate_test_images(condition)

        # Évaluation
        condition_results = []
        for image in test_images:
            colorized = colorization_model.predict(image)
            quality = evaluate_colorization_quality(image, colorized)
            condition_results.append(quality)

        results[condition] = {
            'mean_PSNR': np.mean([r['PSNR'] for r in condition_results]),
            'mean_SSIM': np.mean([r['SSIM'] for r in condition_results]),
            'mean_Delta_E': np.mean([r['Delta_E_mean'] for r in condition_results])
        }

    return results
```

---

## 9.7 Applications éthiques et artistiques

### 9.7.1 Considérations éthiques

**Authenticité historique :**
- Respect des conventions colorimétriques d'époque
- Documentation des modifications apportées
- Transparence sur les méthodes utilisées

**Droits d'auteur :**
- Colorisation d'œuvres dans le domaine public
- Respect des intentions artistiques originales
- Consentement des ayants droit

### 9.7.2 Applications artistiques

**Colorisation créative :**
```python
def artistic_colorization(image, style='vangogh'):
    """
    Colorisation artistique selon différents styles
    """
    style_models = {
        'vangogh': load_vangogh_model(),
        'monet': load_monet_model(),
        'picasso': load_picasso_model(),
        'modern': load_modern_model()
    }

    if style in style_models:
        return style_models[style].predict(image)
    else:
        return default_colorization_model.predict(image)
```

**Génération de variations :**
```python
def generate_color_variations(image, n_variations=5):
    """
    Génère plusieurs versions colorisées d'une image
    """
    variations = []

    for i in range(n_variations):
        # Variation des paramètres du modèle
        variation = colorization_model.predict(image, variation_params[i])
        variations.append(variation)

    return variations
```

---

## 9.8 Synthèse du chapitre

### Points clés à retenir

1. **Types de dégradation** : historique, numérique, accidentelle
2. **Méthodes traditionnelles** : manuelle, luminance, propagation
3. **CNN et GANs** : architectures spécialisées pour la colorisation
4. **Transfer learning** : adaptation de modèles pré-entraînés
5. **Applications** : vidéo, historique, artistique

### Exercice pratique

1. Implémentez un petit modèle de colorisation avec un autoencodeur
2. Testez sur des images en niveaux de gris
3. Évaluez la qualité avec les métriques ΔE
4. Comparez avec une colorisation manuelle

### Questions de réflexion

- Comment l'IA peut-elle apprendre les conventions colorimétriques historiques ?
- Quelles sont les limites éthiques de la colorisation automatique ?
- Comment améliorer la cohérence temporelle en vidéo ?

### Prochain chapitre

Maintenant que nous maîtrisons la reconstruction de couleurs, explorons **la détection d'objets et le rôle de la couleur**.

---

## 📚 Références et lectures complémentaires

- **Image Colorization** papers sur arXiv
- **Deep Learning for Image Colorization** de Satoshi Iizuka
- **Colorful Image Colorization** de Richard Zhang
- Collections de photographies historiques restaurées

---

*« Rendre la couleur à ce qui l'a perdue est un acte de mémoire. »* - Philosophie de la restauration
