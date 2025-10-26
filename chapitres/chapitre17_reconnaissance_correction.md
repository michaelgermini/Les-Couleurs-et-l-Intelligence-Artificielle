# 📘 Chapitre 17 : Reconnaissance et correction automatique des couleurs

## Introduction

L'intelligence artificielle peut non seulement analyser les couleurs, mais aussi les corriger automatiquement. Que ce soit pour améliorer la qualité d'images, corriger des problèmes de balance des blancs, ou adapter les couleurs à des standards spécifiques, les algorithmes de reconnaissance et correction sont essentiels.

Dans ce chapitre, nous explorerons les techniques pour identifier automatiquement les problèmes colorimétriques et les corriger avec précision.

---

## 17.1 Détection de problèmes colorimétriques

### 17.1.1 Analyse de balance des blancs

**Méthodes automatiques :**
```python
def detect_white_balance_issues(image):
    """
    Détecte les problèmes de balance des blancs
    """
    # Conversion LAB
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)

    # Analyse des canaux
    L, a, b = cv2.split(lab)

    # Métriques de balance
    metrics = {}

    # Balance des canaux RGB
    rgb = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    b, g, r = cv2.split(rgb)
    metrics['rgb_balance'] = {
        'mean_b': np.mean(b), 'std_b': np.std(b),
        'mean_g': np.mean(g), 'std_g': np.std(g),
        'mean_r': np.mean(r), 'std_r': np.std(r)
    }

    # Température de couleur estimée
    metrics['estimated_temperature'] = estimate_color_temperature(image)

    # Dominante colorimétrique
    metrics['color_cast'] = detect_color_cast(lab)

    # Contraste et saturation
    metrics['contrast'] = np.std(L)
    metrics['saturation'] = np.sqrt(np.std(a)**2 + np.std(b)**2)

    return metrics, identify_issues(metrics)
```

**Estimation de température :**
```python
def estimate_color_temperature(image):
    """
    Estime la température de couleur d'une image
    """
    # Méthode Gray World
    rgb = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    b, g, r = cv2.split(rgb.astype(float))

    # Supposons que la moyenne du canal vert représente le gris
    mean_r, mean_g, mean_b = np.mean(r), np.mean(g), np.mean(b)

    # Correction basée sur le canal vert
    r_corrected = r * (mean_g / mean_r) if mean_r > 0 else r
    b_corrected = b * (mean_g / mean_b) if mean_b > 0 else b

    # Température basée sur le rapport R/B
    if mean_b > 0:
        rb_ratio = np.mean(r_corrected) / np.mean(b_corrected)

        # Mapping approximatif vers Kelvin
        if rb_ratio < 0.8:
            temperature = 3000  # Chaud
        elif rb_ratio < 1.2:
            temperature = 5000  # Neutre
        elif rb_ratio < 1.5:
            temperature = 6500  # Froid
        else:
            temperature = 10000  # Très froid
    else:
        temperature = 5000  # Défaut

    return temperature
```

### 17.1.2 Détection de dominantes colorées

**Analyse de cast colorimétrique :**
```python
def detect_color_cast(lab_image):
    """
    Détecte les dominantes colorimétriques
    """
    L, a, b = cv2.split(lab_image)

    # Analyse des canaux a* et b*
    mean_a = np.mean(a)
    mean_b = np.mean(b)
    std_a = np.std(a)
    std_b = np.std(b)

    # Détection de dominantes
    casts = {}

    # Rouge/Vert (canal a*)
    if abs(mean_a) > 10:  # Seuil significatif
        if mean_a > 0:
            casts['red_cast'] = mean_a
        else:
            casts['green_cast'] = -mean_a

    # Jaune/Bleu (canal b*)
    if abs(mean_b) > 10:
        if mean_b > 0:
            casts['yellow_cast'] = mean_b
        else:
            casts['blue_cast'] = -mean_b

    return casts
```

### 17.1.3 Classification de problèmes

**Système de classification :**
```python
def classify_color_issues(image):
    """
    Classifie les problèmes colorimétriques d'une image
    """
    issues = []

    # Balance des blancs
    wb_metrics, wb_issues = detect_white_balance_issues(image)
    issues.extend(wb_issues)

    # Exposition
    exposure_issues = detect_exposure_issues(image)
    issues.extend(exposure_issues)

    # Saturation
    saturation_issues = detect_saturation_issues(image)
    issues.extend(saturation_issues)

    # Contraste
    contrast_issues = detect_contrast_issues(image)
    issues.extend(contrast_issues)

    # Bruit colorimétrique
    noise_issues = detect_color_noise(image)
    issues.extend(noise_issues)

    # Métamérisme (si applicable)
    metamerism_issues = detect_metamerism_issues(image)
    issues.extend(metamerism_issues)

    return issues
```

---

## 17.2 Correction automatique

### 17.2.1 Correction de balance des blancs

**Algorithmes de correction :**
```python
def automatic_white_balance(image, method='gray_world'):
    """
    Correction automatique de balance des blancs
    """
    if method == 'gray_world':
        return gray_world_correction(image)
    elif method == 'white_patch':
        return white_patch_correction(image)
    elif method == 'retinex':
        return retinex_correction(image)
    elif method == 'neural':
        return neural_white_balance(image)
    else:
        return image  # Pas de correction

def gray_world_correction(image):
    """
    Correction par méthode Gray World
    """
    rgb = cv2.cvtColor(image, cv2.COLOR_RGB2BGR).astype(float)
    r, g, b = cv2.split(rgb)

    # Moyennes des canaux
    mean_r, mean_g, mean_b = np.mean(r), np.mean(g), np.mean(b)

    # Facteurs de correction (canal vert comme référence)
    scale_r = mean_g / mean_r if mean_r > 0 else 1
    scale_b = mean_g / mean_b if mean_b > 0 else 1

    # Application
    r_corrected = cv2.convertScaleAbs(r * scale_r)
    b_corrected = cv2.convertScaleAbs(b * scale_b)

    # Recombinaison
    corrected = cv2.merge([b_corrected, g, r_corrected])
    return cv2.cvtColor(corrected, cv2.COLOR_BGR2RGB)

def white_patch_correction(image):
    """
    Correction par méthode White Patch (recherche du blanc le plus clair)
    """
    rgb = cv2.cvtColor(image, cv2.COLOR_RGB2BGR).astype(float)
    r, g, b = cv2.split(rgb)

    # Recherche des valeurs maximales (supposées être du blanc)
    max_r, max_g, max_b = np.percentile(r, 99), np.percentile(g, 99), np.percentile(b, 99)

    # Facteurs de correction
    scale_r = 255 / max_r if max_r > 0 else 1
    scale_g = 255 / max_g if max_g > 0 else 1
    scale_b = 255 / max_b if max_b > 0 else 1

    # Application
    r_corrected = cv2.convertScaleAbs(r * scale_r)
    g_corrected = cv2.convertScaleAbs(g * scale_g)
    b_corrected = cv2.convertScaleAbs(b * scale_b)

    # Recombinaison
    corrected = cv2.merge([b_corrected, g_corrected, r_corrected])
    return cv2.cvtColor(corrected, cv2.COLOR_BGR2RGB)
```

### 17.2.2 Correction d'exposition

**Ajustement automatique :**
```python
def automatic_exposure_correction(image):
    """
    Correction automatique de l'exposition
    """
    # Conversion LAB pour analyse perceptive
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    L, a, b = cv2.split(lab)

    # Histogramme de luminance
    hist = cv2.calcHist([L], [0], None, [256], [0, 256])

    # Recherche du pic principal (zone d'intérêt)
    peak_idx = np.argmax(hist)

    # Calcul du gamma optimal
    if peak_idx < 80:  # Sous-exposition
        gamma = 0.7
    elif peak_idx > 160:  # Sur-exposition
        gamma = 1.3
    else:
        gamma = 1.0  # Exposition correcte

    # Application du gamma
    corrected = apply_gamma_correction(image, gamma)

    return corrected

def apply_gamma_correction(image, gamma=1.0):
    """
    Applique une correction gamma
    """
    # Table de correspondance gamma
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255
                      for i in np.arange(0, 256)]).astype("uint8")

    # Application
    return cv2.LUT(image, table)
```

### 17.2.3 Correction de saturation

**Ajustement intelligent :**
```python
def automatic_saturation_correction(image, target_saturation=0.7):
    """
    Correction automatique de la saturation
    """
    # Conversion HSV
    hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV).astype(float)
    h, s, v = cv2.split(hsv)

    # Saturation actuelle
    current_saturation = np.mean(s) / 255

    # Facteur de correction
    if current_saturation < 0.3:  # Sous-saturé
        correction_factor = target_saturation / current_saturation if current_saturation > 0 else 2.0
    elif current_saturation > 0.8:  # Sur-saturé
        correction_factor = target_saturation / current_saturation
    else:
        correction_factor = 1.0  # Saturation correcte

    # Application
    s_corrected = cv2.convertScaleAbs(s * correction_factor)

    # Recombinaison
    corrected_hsv = cv2.merge([h, s_corrected, v])
    corrected = cv2.cvtColor(corrected_hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)

    return corrected
```

### 17.2.4 Correction de contraste

**Amélioration adaptative :**
```python
def automatic_contrast_correction(image, method='clahe'):
    """
    Correction automatique du contraste
    """
    if method == 'clahe':
        return clahe_contrast_enhancement(image)
    elif method == 'histogram_equalization':
        return histogram_equalization(image)
    elif method == 'gamma_correction':
        return gamma_contrast_correction(image)
    else:
        return image

def clahe_contrast_enhancement(image):
    """
    Amélioration du contraste par CLAHE (Contrast Limited Adaptive Histogram Equalization)
    """
    # Conversion LAB
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    L, a, b = cv2.split(lab)

    # CLAHE
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    L_corrected = clahe.apply(L)

    # Recombinaison
    corrected_lab = cv2.merge([L_corrected, a, b])
    corrected = cv2.cvtColor(corrected_lab, cv2.COLOR_LAB2RGB)

    return corrected
```

---

## 17.3 Réseaux de neurones pour la correction

### 17.3.1 CNN pour correction automatique

**Architecture spécialisée :**
```python
def build_color_correction_network(input_shape=(256, 256, 3)):
    """
    Réseau de neurones pour la correction colorimétrique
    """
    inputs = Input(shape=input_shape)

    # Encodeur
    x = Conv2D(64, (3,3), activation='relu', padding='same')(inputs)
    x = BatchNormalization()(x)
    x = MaxPooling2D((2,2))(x)

    x = Conv2D(128, (3,3), activation='relu', padding='same')(x)
    x = BatchNormalization()(x)
    x = MaxPooling2D((2,2))(x)

    x = Conv2D(256, (3,3), activation='relu', padding='same')(x)
    x = BatchNormalization()(x)
    x = MaxPooling2D((2,2))(x)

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

    # Sortie corrigée
    outputs = Conv2D(3, (3,3), activation='sigmoid', padding='same')(x)

    model = Model(inputs=inputs, outputs=outputs)
    return model
```

### 17.3.2 Entraînement du modèle

**Préparation des données :**
```python
def prepare_correction_dataset(image_pairs, patch_size=256, n_patches=1000):
    """
    Prépare un dataset d'images avant/après correction
    """
    X, y = [], []

    for before, after in image_pairs:
        # Extraction de patches aléatoires
        for _ in range(n_patches // len(image_pairs)):
            # Patch aléatoire
            h, w = before.shape[:2]
            y_start = np.random.randint(0, h - patch_size)
            x_start = np.random.randint(0, w - patch_size)

            before_patch = before[y_start:y_start+patch_size, x_start:x_start+patch_size]
            after_patch = after[y_start:y_start+patch_size, x_start:x_start+patch_size]

            # Augmentation
            before_patch = apply_augmentation(before_patch)
            after_patch = apply_augmentation(after_patch)

            X.append(before_patch)
            y.append(after_patch)

    return np.array(X) / 255.0, np.array(y) / 255.0
```

**Loss personnalisée :**
```python
def color_correction_loss(y_true, y_pred):
    """
    Loss spécialisée pour la correction colorimétrique
    """
    # Loss de reconstruction
    reconstruction_loss = K.mean(K.abs(y_true - y_pred))

    # Loss perceptuelle (différences dans LAB)
    y_true_lab = rgb_to_lab_tensor(y_true)
    y_pred_lab = rgb_to_lab_tensor(y_pred)
    perceptual_loss = K.mean(K.abs(y_true_lab - y_pred_lab))

    # Loss de contraste
    contrast_loss = contrast_preservation_loss(y_true, y_pred)

    # Loss de saturation
    saturation_loss = saturation_preservation_loss(y_true, y_pred)

    return (reconstruction_loss +
            0.5 * perceptual_loss +
            0.2 * contrast_loss +
            0.1 * saturation_loss)
```

### 17.3.3 Application en temps réel

**Correction en temps réel :**
```python
def real_time_color_correction(video_stream, correction_model):
    """
    Correction colorimétrique en temps réel
    """
    while True:
        # Capture frame
        frame = video_stream.read()

        if frame is None:
            break

        # Prétraitement
        processed_frame = preprocess_frame(frame)

        # Correction IA
        corrected_frame = correction_model.predict(processed_frame[None, ...])[0]

        # Post-traitement
        final_frame = postprocess_frame(corrected_frame)

        # Affichage
        display_frames(frame, final_frame)

        # Contrôle utilisateur
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video_stream.release()
    cv2.destroyAllWindows()
```

---

## 17.4 Applications spécialisées

### 17.4.1 Correction pour l'impression

**Adaptation CMJN :**
```python
def print_color_correction(image, print_profile='standard'):
    """
    Correction pour l'impression selon le profil
    """
    # Conversion RGB → LAB
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)

    # Application du profil d'impression
    if print_profile == 'standard':
        # Correction gamma pour l'impression
        correction_matrix = get_standard_print_correction()
    elif print_profile == 'photo':
        correction_matrix = get_photo_print_correction()
    elif print_profile == 'art':
        correction_matrix = get_art_print_correction()

    # Application de la correction
    corrected_lab = apply_correction_matrix(lab, correction_matrix)

    # Conversion LAB → RGB
    corrected_rgb = cv2.cvtColor(corrected_lab, cv2.COLOR_LAB2RGB)

    return corrected_rgb
```

### 17.4.2 Correction pour daltonisme

**Adaptation pour malvoyants :**
```python
def daltonism_correction(image, daltonism_type='deuteranopia'):
    """
    Correction pour différents types de daltonisme
    """
    # Matrices de correction pour daltonisme
    correction_matrices = {
        'protanopia': np.array([
            [0.567, 0.433, 0],
            [0.558, 0.442, 0],
            [0, 0.242, 0.758]
        ]),
        'deuteranopia': np.array([
            [0.625, 0.375, 0],
            [0.7, 0.3, 0],
            [0, 0.3, 0.7]
        ]),
        'tritanopia': np.array([
            [0.95, 0.05, 0],
            [0, 0.433, 0.567],
            [0, 0.475, 0.525]
        ])
    }

    if daltonism_type in correction_matrices:
        # Conversion RGB → LMS (Long, Medium, Short cones)
        rgb_to_lms = np.array([
            [0.31399022, 0.15537241, 0.01775239],
            [0.63951294, 0.75789446, 0.10944209],
            [0.04649755, 0.08670142, 0.87256922]
        ])

        # Application de la correction
        lms = np.dot(image.reshape(-1, 3), rgb_to_lms.T)
        corrected_lms = np.dot(lms, correction_matrices[daltonism_type].T)

        # LMS → RGB
        lms_to_rgb = np.linalg.inv(rgb_to_lms)
        corrected_rgb = np.dot(corrected_lms, lms_to_rgb.T)

        # Reshape et clamping
        corrected_image = corrected_rgb.reshape(image.shape)
        corrected_image = np.clip(corrected_image, 0, 255).astype(np.uint8)

        return corrected_image
    else:
        return image
```

### 17.4.3 Correction pour écrans

**Calibration d'affichage :**
```python
def display_calibration_correction(image, display_profile):
    """
    Correction selon le profil d'affichage
    """
    # Profils d'affichage courants
    display_profiles = {
        'sRGB': get_srgb_correction_matrix(),
        'AdobeRGB': get_adobergb_correction_matrix(),
        'P3': get_display_p3_correction_matrix(),
        'HDR': get_hdr_correction_matrix()
    }

    if display_profile in display_profiles:
        correction_matrix = display_profiles[display_profile]

        # Application de la correction
        corrected = apply_color_matrix(image, correction_matrix)

        return corrected
    else:
        return image
```

---

## 17.5 Évaluation et validation

### 17.5.1 Métriques de correction

**Évaluation quantitative :**
```python
def evaluate_correction_quality(original, corrected, ground_truth=None):
    """
    Évalue la qualité d'une correction colorimétrique
    """
    evaluation = {}

    # Conversion LAB pour évaluation perceptuelle
    original_lab = cv2.cvtColor(original, cv2.COLOR_RGB2LAB)
    corrected_lab = cv2.cvtColor(corrected, cv2.COLOR_RGB2LAB)

    if ground_truth is not None:
        ground_truth_lab = cv2.cvtColor(ground_truth, cv2.COLOR_RGB2LAB)

        # Erreur par rapport à la vérité terrain
        mse = np.mean((corrected_lab.astype(float) - ground_truth_lab.astype(float)) ** 2)
        evaluation['mse_to_ground_truth'] = mse

        # ΔE moyen
        delta_e_values = []
        for i in range(min(1000, original.shape[0] * original.shape[1])):
            y, x = i // original.shape[1], i % original.shape[1]
            delta_e = delta_e_2000(corrected_lab[y,x], ground_truth_lab[y,x])
            delta_e_values.append(delta_e)
        evaluation['mean_delta_e'] = np.mean(delta_e_values)

    # Amélioration des métriques
    original_metrics = calculate_image_metrics(original)
    corrected_metrics = calculate_image_metrics(corrected)

    evaluation['contrast_improvement'] = corrected_metrics['contrast'] - original_metrics['contrast']
    evaluation['saturation_improvement'] = corrected_metrics['saturation'] - original_metrics['saturation']
    evaluation['balance_improvement'] = corrected_metrics['balance'] - original_metrics['balance']

    return evaluation
```

### 17.5.2 Tests A/B automatiques

**Comparaison de méthodes :**
```python
def compare_correction_methods(image, methods=['gray_world', 'white_patch', 'neural']):
    """
    Compare différentes méthodes de correction
    """
    results = {}

    for method in methods:
        # Application de la correction
        if method == 'neural' and hasattr(self, 'correction_model'):
            corrected = self.correction_model.predict(preprocess_image(image)[None, ...])[0]
            corrected = (corrected * 255).astype(np.uint8)
        else:
            corrected = automatic_white_balance(image, method)

        # Évaluation
        if method == 'neural':
            # Métriques spécifiques au modèle
            evaluation = evaluate_neural_correction(image, corrected)
        else:
            # Métriques traditionnelles
            evaluation = evaluate_traditional_correction(image, corrected)

        results[method] = {
            'corrected_image': corrected,
            'evaluation': evaluation,
            'processing_time': time_correction(image, method)
        }

    # Recommandation
    best_method = select_best_method(results)

    return results, best_method
```

---

## 17.6 Applications avancées

### 17.6.1 Correction pour réalité augmentée

**Adaptation AR :**
```python
def ar_color_correction(real_world_image, virtual_overlay):
    """
    Correction pour cohérence AR
    """
    # Analyse de l'éclairage réel
    lighting_analysis = analyze_real_lighting(real_world_image)

    # Adaptation des couleurs virtuelles
    adapted_overlay = adapt_virtual_colors(virtual_overlay, lighting_analysis)

    # Correction de cohérence
    corrected = ensure_color_consistency(real_world_image, adapted_overlay)

    return corrected
```

### 17.6.2 Correction pour vision artificielle

**Optimisation pour IA :**
```python
def ai_vision_color_correction(image, target_ai_model):
    """
    Correction optimisée pour un modèle d'IA spécifique
    """
    # Analyse des préférences du modèle
    model_preferences = analyze_model_color_preferences(target_ai_model)

    # Correction adaptative
    corrected = adaptive_correction(image, model_preferences)

    # Validation de performance
    performance_improvement = validate_ai_performance(corrected, target_ai_model)

    return corrected, performance_improvement
```

---

## 17.7 Synthèse du chapitre

### Points clés à retenir

1. **Détection automatique** : balance, exposition, saturation, contraste
2. **Correction algorithmique** : Gray World, White Patch, CLAHE
3. **Correction IA** : réseaux de neurones spécialisés
4. **Applications spécialisées** : impression, daltonisme, écrans
5. **Évaluation** : métriques perceptuelles et techniques

### Exercice pratique

1. Implémentez un système de détection automatique de problèmes colorimétriques
2. Comparez différentes méthodes de correction sur un dataset
3. Créez un pipeline de correction automatique complet
4. Évaluez l'amélioration de qualité

### Questions de réflexion

- Comment l'IA peut-elle apprendre les préférences de correction ?
- Quelles sont les limites de la correction automatique ?
- Comment adapter les méthodes à différents contextes culturels ?

### Prochain chapitre

Maintenant que nous maîtrisons la correction automatique, explorons **la création d'un générateur d'images colorées avec OpenAI API**.

---

## 📚 Références et lectures complémentaires

- **Color Correction Handbook** de Alexis Van Hurkman
- **Digital Color Management** de Giorgianni & Madden
- **Computer Vision** papers sur la correction automatique
- OpenCV et scikit-image documentations

---

*« La correction automatique transforme les imperfections en perfection calculée. »* - Philosophie de l'automatisation
