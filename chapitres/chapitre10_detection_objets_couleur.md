# 📘 Chapitre 10 : La détection d'objets et le rôle de la couleur

## Introduction

La couleur est un indice visuel puissant pour la détection et la reconnaissance d'objets. Dans ce chapitre, nous explorerons comment les algorithmes de vision par ordinateur utilisent l'information colorimétrique pour identifier et localiser les objets dans les images.

Que ce soit pour la conduite autonome, la surveillance, ou l'analyse d'images médicales, comprendre le rôle de la couleur dans la détection d'objets est crucial.

---

## 10.1 Rôle de la couleur dans la perception d'objets

### 10.1.1 Couleur comme indice de segmentation

**Segmentation par couleur :**
- **GrowCut** : croissance de régions basée sur la similarité de couleur
- **GrabCut** : segmentation interactive avec modèles de couleur
- **SLIC** : superpixels basés sur la proximité couleur-espace

```python
def color_based_segmentation(image, seeds):
    """
    Segmentation basée sur la couleur avec algorithme GrowCut
    """
    # Initialisation avec les seeds
    labels = np.zeros(image.shape[:2])
    for seed in seeds:
        x, y, label = seed['x'], seed['y'], seed['label']
        labels[y, x] = label

    # Modèle de couleur pour chaque label
    color_models = {}
    for label in set(seeds):
        mask = labels == label
        pixels = image[mask]
        color_models[label] = {
            'mean': np.mean(pixels, axis=0),
            'covariance': np.cov(pixels.T)
        }

    # Propagation itérative
    for iteration in range(max_iterations):
        # Calcul des distances de Mahalanobis
        distances = np.zeros((*labels.shape, len(color_models)))

        for label, model in color_models.items():
            diff = image - model['mean']
            inv_cov = np.linalg.inv(model['covariance'])
            distances[:,:,label] = np.sqrt(np.sum(diff * (diff @ inv_cov), axis=2))

        # Attribution du label le plus probable
        new_labels = np.argmin(distances, axis=2)

        if np.array_equal(labels, new_labels):
            break

        labels = new_labels

    return labels
```

### 10.1.2 Modèles de couleur d'objets

**Histogrammes de couleur par objet :**
```python
def object_color_model(image, object_mask):
    """
    Construit un modèle de couleur pour un objet
    """
    # Pixels de l'objet
    object_pixels = image[object_mask > 0]

    # Histogramme dans différents espaces colorimétriques
    models = {}

    # RGB
    hist_rgb = cv2.calcHist([object_pixels], [0,1,2], None, [8,8,8], [0,256,0,256,0,256])
    models['rgb'] = cv2.normalize(hist_rgb, hist_rgb).flatten()

    # HSV (plus intuitif pour la couleur)
    hsv_pixels = cv2.cvtColor(object_pixels.reshape(1,-1,3), cv2.COLOR_RGB2HSV)
    hist_hsv = cv2.calcHist([hsv_pixels], [0,1,2], None, [8,8,8], [0,180,0,256,0,256])
    models['hsv'] = cv2.normalize(hist_hsv, hist_hsv).flatten()

    # LAB (perceptuel)
    lab_pixels = cv2.cvtColor(object_pixels.reshape(1,-1,3), cv2.COLOR_RGB2LAB)
    hist_lab = cv2.calcHist([lab_pixels], [0,1,2], None, [8,8,8], [0,256,0,256,0,256])
    models['lab'] = cv2.normalize(hist_lab, hist_lab).flatten()

    return models
```

### 10.1.3 Invariance colorimétrique

**Balance des blancs automatique :**
```python
def automatic_white_balance(image):
    """
    Balance des blancs automatique pour invariance à l'éclairage
    """
    # Méthode Gray World
    r, g, b = cv2.split(image.astype(float))

    # Correction par la moyenne du canal vert
    mean_r, mean_g, mean_b = np.mean(r), np.mean(g), np.mean(b)

    r_corrected = r * (mean_g / mean_r)
    b_corrected = b * (mean_g / mean_b)

    # Recombinaison
    corrected = cv2.merge([r_corrected, g, b_corrected])
    return np.clip(corrected, 0, 255).astype(np.uint8)
```

**Normalisation colorimétrique :**
```python
def color_normalization(image, reference_white=None):
    """
    Normalisation colorimétrique pour invariance
    """
    if reference_white is None:
        # Estimation du point blanc
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        reference_white = np.percentile(lab, 99, axis=(0,1))

    # Transformation vers l'espace normalisé
    normalized = image.astype(float)
    normalized = normalized / reference_white * 100

    return np.clip(normalized, 0, 255).astype(np.uint8)
```

---

## 10.2 Détection d'objets basée couleur

### 10.2.1 Backprojection d'histogramme

**Principe :**
```python
def histogram_backprojection(image, object_histogram, space='hsv'):
    """
    Backprojection d'histogramme pour la détection par couleur
    """
    # Conversion dans l'espace approprié
    if space == 'hsv':
        converted = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
    elif space == 'lab':
        converted = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    else:
        converted = image

    # Calcul de la probabilité pour chaque pixel
    backproj = np.zeros(image.shape[:2])

    for i in range(image.shape[0]):
        for j in range(image.shape[1]):
            pixel = converted[i, j]

            # Indice dans l'histogramme
            bin_idx = calculate_bin_index(pixel, space)

            # Probabilité selon l'histogramme
            backproj[i, j] = object_histogram[bin_idx]

    # Normalisation et seuillage
    backproj = cv2.normalize(backproj, None, 0, 255, cv2.NORM_MINMAX)
    _, thresholded = cv2.threshold(backproj, 50, 255, cv2.THRESH_BINARY)

    return thresholded
```

**Tracking par couleur :**
```python
def color_based_tracking(video_frames, initial_bbox, object_model):
    """
    Tracking d'objet basé sur la couleur
    """
    tracks = []

    for frame in video_frames:
        # Backprojection
        backproj = histogram_backprojection(frame, object_model['histogram'])

        # Recherche du centre de masse
        moments = cv2.moments(backproj)
        if moments['m00'] > 0:
            center_x = int(moments['m10'] / moments['m00'])
            center_y = int(moments['m01'] / moments['m00'])

            # Mise à jour de la bbox
            bbox = update_bbox(center_x, center_y, initial_bbox)
            tracks.append(bbox)

            # Mise à jour du modèle couleur
            object_mask = create_mask_from_bbox(frame, bbox)
            object_model = update_color_model(frame, object_mask)

    return tracks
```

### 10.2.2 CamShift (Continuously Adaptive Mean Shift)

**Algorithme adaptatif :**
```python
def camshift_tracking(image, initial_region, object_histogram):
    """
    Tracking avec l'algorithme CamShift
    """
    # Backprojection
    backproj = histogram_backprojection(image, object_histogram)

    # Conversion en niveaux de gris
    backproj_gray = backproj.astype(np.uint8)

    # Recherche de la région
    if hasattr(cv2, 'CamShift'):
        # OpenCV avec CamShift
        tracks = cv2.CamShift(backproj_gray, initial_region, criteria)
    else:
        # MeanShift comme fallback
        tracks = cv2.meanShift(backproj_gray, initial_region, criteria)

    return tracks
```

---

## 10.3 Réseaux de neurones pour détection couleur

### 10.3.1 R-CNN et variantes

**Fast R-CNN avec caractéristiques couleur :**
```python
def fast_rcnn_color_features(image, proposals):
    """
    Fast R-CNN avec extraction de caractéristiques couleur
    """
    # Extraction des régions d'intérêt (RoI)
    roi_features = []

    for proposal in proposals:
        # Extraction de la région
        roi = extract_roi(image, proposal)

        # Caractéristiques couleur
        color_features = extract_color_features(roi)

        # Caractéristiques CNN
        cnn_features = vgg_model.predict(roi)

        # Fusion
        combined_features = np.concatenate([cnn_features.flatten(), color_features])
        roi_features.append(combined_features)

    return np.array(roi_features)
```

### 10.3.2 YOLO avec attention couleur

**YOLO color-aware :**
```python
def yolo_color_detection(image, color_targets):
    """
    YOLO spécialisé pour la détection par couleur
    """
    # Prédictions YOLO standard
    boxes, scores, classes = yolo_model.predict(image)

    # Filtrage par couleur
    color_detections = []

    for box, score, class_id in zip(boxes, scores, classes):
        # Extraction de la région
        region = extract_region(image, box)

        # Analyse couleur
        dominant_colors = get_dominant_colors(region, n_colors=3)

        # Vérification des couleurs cibles
        for color_target in color_targets:
            if color_match(dominant_colors, color_target):
                color_detections.append({
                    'box': box,
                    'score': score,
                    'class': class_id,
                    'colors': dominant_colors
                })

    return color_detections
```

### 10.3.3 Mask R-CNN pour segmentation couleur

**Segmentation pixel par pixel :**
```python
def mask_rcnn_color_segmentation(image):
    """
    Segmentation avec Mask R-CNN spécialisé couleur
    """
    # Prédictions du modèle
    results = mask_model.detect([image])

    # Extraction des masques
    masks = results[0]['masks']

    # Attribution des couleurs
    segmented = np.zeros((*image.shape[:2], 3))

    for i, mask in enumerate(masks):
        # Couleur unique par instance
        color = generate_unique_color(i)

        # Application du masque
        segmented[mask] = color

    return segmented, results[0]['class_ids'], results[0]['scores']
```

---

## 10.4 Applications spécialisées

### 10.4.1 Détection dans des conditions spécifiques

**Environnements à faible éclairage :**
```python
def low_light_color_detection(image):
    """
    Détection d'objets dans des conditions de faible éclairage
    """
    # Amplification du signal couleur
    amplified = amplify_color_channels(image)

    # Réduction du bruit
    denoised = cv2.fastNlMeansDenoisingColored(amplified)

    # Détection spécialisée
    detections = low_light_detector.predict(denoised)

    return detections
```

**Images médicales :**
```python
def medical_color_detection(image, modality='dermoscopy'):
    """
    Détection spécialisée pour l'imagerie médicale
    """
    modality_models = {
        'dermoscopy': skin_lesion_model,
        'endoscopy': endoscopic_model,
        'pathology': pathology_model
    }

    if modality in modality_models:
        # Prétraitement spécifique
        preprocessed = preprocess_medical_image(image, modality)

        # Détection avec modèle spécialisé
        detections = modality_models[modality].predict(preprocessed)

        # Post-traitement médical
        results = postprocess_medical_detections(detections, modality)

        return results
```

### 10.4.2 Détection en temps réel

**Optimisation pour la vidéo :**
```python
def real_time_color_detection(video_stream):
    """
    Détection couleur en temps réel optimisée
    """
    while True:
        # Capture frame
        frame = video_stream.read()

        # Prétraitement rapide
        processed = preprocess_fast(frame)

        # Détection
        detections = fast_detector.predict(processed)

        # Filtrage par couleur
        color_filtered = filter_by_color(detections, target_colors)

        # Affichage
        visualize_detections(frame, color_filtered)

        # Contrôle de fréquence
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
```

### 10.4.3 Recherche visuelle par couleur

**Indexation et recherche :**
```python
def build_color_search_index(image_database):
    """
    Construit un index de recherche par couleur
    """
    index = {}

    for image_path in image_database:
        image = cv2.imread(image_path)

        # Extraction des caractéristiques couleur
        color_features = {
            'histogram': compute_color_histogram(image),
            'dominant_colors': get_dominant_colors(image, 5),
            'color_moments': compute_color_moments(image),
            'texture_colors': compute_color_texture(image)
        }

        index[image_path] = color_features

    return index
```

**Recherche par similarité :**
```python
def search_by_color_similarity(query_image, color_index, method='histogram'):
    """
    Recherche d'images similaires par couleur
    """
    # Caractéristiques de la requête
    query_features = extract_color_features(query_image, method)

    # Calcul des similarités
    similarities = {}

    for image_path, features in color_index.items():
        if method == 'histogram':
            similarity = cv2.compareHist(query_features, features['histogram'],
                                       cv2.HISTCMP_CORREL)
        elif method == 'dominant_colors':
            similarity = color_similarity(query_features, features['dominant_colors'])

        similarities[image_path] = similarity

    # Tri par similarité décroissante
    return sorted(similarities.items(), key=lambda x: x[1], reverse=True)
```

---

## 10.5 Métriques et évaluation

### 10.5.1 Évaluation de détection

**Précision et rappel par couleur :**
```python
def evaluate_color_detection(detections, ground_truth, iou_threshold=0.5):
    """
    Évalue les performances de détection par couleur
    """
    # Filtrage des détections par couleur
    color_detections = filter_detections_by_color(detections, target_color)

    # Calcul IoU pour chaque détection
    ious = []
    for detection in color_detections:
        best_iou = 0
        for gt in ground_truth:
            iou = calculate_iou(detection['box'], gt['box'])
            best_iou = max(best_iou, iou)

        if best_iou >= iou_threshold:
            ious.append(best_iou)

    # Métriques
    precision = len(ious) / len(color_detections) if color_detections else 0
    recall = len(ious) / len(ground_truth) if ground_truth else 0

    return precision, recall, ious
```

### 10.5.2 Robustesse colorimétrique

**Tests de robustesse :**
```python
def robustness_color_tests(detection_model):
    """
    Teste la robustesse du modèle face aux variations colorimétriques
    """
    test_conditions = [
        'normal_lighting', 'low_light', 'overexposed', 'underexposed',
        'artificial_light', 'mixed_lighting', 'color_cast', 'noise'
    ]

    results = {}

    for condition in test_conditions:
        # Génération du dataset de test
        test_images, test_annotations = generate_test_data(condition)

        # Évaluation
        precision, recall = evaluate_color_detection(
            detection_model.predict(test_images), test_annotations
        )

        results[condition] = {
            'precision': precision,
            'recall': recall,
            'f1_score': 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        }

    return results
```

### 10.5.3 Analyse d'erreurs

**Analyse qualitative :**
```python
def error_analysis_color_detection(predictions, ground_truth):
    """
    Analyse qualitative des erreurs de détection couleur
    """
    errors = {
        'false_positives': [],
        'false_negatives': [],
        'color_confusions': []
    }

    # Identification des faux positifs
    for pred in predictions:
        if not any(calculate_iou(pred['box'], gt['box']) > 0.5 for gt in ground_truth):
            errors['false_positives'].append(pred)

    # Identification des faux négatifs
    for gt in ground_truth:
        if not any(calculate_iou(pred['box'], gt['box']) > 0.5 for pred in predictions):
            errors['false_negatives'].append(gt)

    # Analyse des confusions de couleur
    for pred in predictions:
        if any(calculate_iou(pred['box'], gt['box']) > 0.5 for gt in ground_truth):
            # Couleur prédite vs couleur réelle
            pred_color = get_dominant_color(extract_region(image, pred['box']))
            gt_color = get_dominant_color(extract_region(image, gt['box']))

            if not color_match(pred_color, gt_color):
                errors['color_confusions'].append({
                    'predicted': pred_color,
                    'ground_truth': gt_color,
                    'confidence': pred['confidence']
                })

    return errors
```

---

## 10.6 Défis et solutions

### 10.6.1 Variations d'éclairage

**Correction d'éclairage :**
```python
def illumination_correction(image):
    """
    Correction des variations d'éclairage pour la détection
    """
    # Estimation de l'illuminant
    illuminant = estimate_illuminant(image)

    # Correction de chromaticité adaptative
    corrected = correct_chromaticity(image, illuminant)

    # Normalisation locale
    normalized = local_color_normalization(corrected)

    return normalized
```

### 10.6.2 Variations de couleur

**Matching robuste :**
```python
def robust_color_matching(image_color, reference_color, tolerance=20):
    """
    Matching couleur robuste aux variations
    """
    # Conversion LAB
    lab_image = cv2.cvtColor(image_color, cv2.COLOR_RGB2LAB)
    lab_reference = cv2.cvtColor(np.uint8([[reference_color]]), cv2.COLOR_RGB2LAB)[0,0]

    # Distance ΔE pour chaque pixel
    delta_e_map = np.zeros(image_color.shape[:2])

    for i in range(image_color.shape[0]):
        for j in range(image_color.shape[1]):
            delta_e_map[i,j] = delta_e_2000(lab_image[i,j], lab_reference)

    # Seuillage adaptatif
    threshold = np.mean(delta_e_map) + tolerance
    mask = delta_e_map <= threshold

    return mask
```

### 10.6.3 Occlusions et superpositions

**Gestion des occlusions :**
```python
def handle_occlusions(detections, depth_map=None):
    """
    Gestion des occlusions dans la détection couleur
    """
    # Tri par confiance
    detections.sort(key=lambda x: x['confidence'], reverse=True)

    # Suppression des doublons (IoU élevé)
    filtered = []
    for detection in detections:
        is_duplicate = False

        for kept in filtered:
            if calculate_iou(detection['box'], kept['box']) > 0.7:
                is_duplicate = True
                break

        if not is_duplicate:
            filtered.append(detection)

    # Si carte de profondeur disponible
    if depth_map is not None:
        # Tri par profondeur
        for detection in filtered:
            center = detection['box'][:2]
            detection['depth'] = depth_map[int(center[1]), int(center[0])]

        filtered.sort(key=lambda x: x['depth'])

    return filtered
```

---

## 10.7 Synthèse du chapitre

### Points clés à retenir

1. **Couleur comme indice** : segmentation et détection d'objets
2. **Modèles colorimétriques** : histogrammes, moments, textures
3. **Invariance** : balance des blancs, normalisation
4. **Algorithmes** : backprojection, CamShift, CNN spécialisés
5. **Applications** : temps réel, médical, recherche visuelle

### Exercice pratique

1. Implémentez un système de détection d'objets par couleur
2. Testez avec différents espaces colorimétriques (RGB, HSV, LAB)
3. Évaluez la robustesse face aux variations d'éclairage
4. Comparez les performances avec et sans information couleur

### Questions de réflexion

- Comment l'IA peut-elle apprendre la sémantique des couleurs d'objets ?
- Quelles sont les limites de la détection basée couleur ?
- Comment combiner couleur et autres indices (forme, texture) ?

### Prochain chapitre

Maintenant que nous comprenons le rôle de la couleur dans la détection d'objets, explorons **le design, l'art et la créativité avec l'IA**.

---

## 📚 Références et lectures complémentaires

- **Object Detection** papers sur arXiv
- **Color in Computer Vision** de Theo Gevers
- **Computer Vision: Algorithms and Applications** de Richard Szeliski
- OpenCV Object Detection tutorial

---

*« La couleur est l'empreinte digitale de la lumière sur les objets. »* - Métaphore technique
