# 📘 Chapitre 11 : Génération d'images avec IA : couleurs et prompts

## Introduction

L'intelligence artificielle a révolutionné la création d'images, permettant de générer des visuels époustouflants à partir de simples descriptions textuelles. Mais comment spécifier et contrôler les couleurs dans ces prompts ? Comment l'IA interprète et rend les instructions colorimétriques ?

Dans ce chapitre, nous explorerons les techniques de prompting pour la génération d'images et comprendrons comment maîtriser l'aspect colorimétrique.

---

## 11.1 Fondements de la génération d'images IA

### 11.1.1 Modèles de diffusion

**Principe de base :**
- **Forward process** : ajout progressif de bruit gaussien
- **Reverse process** : réseau de neurones apprend à débruiter
- **Sampling** : génération d'images à partir de bruit pur

```python
# Processus de diffusion simplifié
def forward_diffusion(image, timesteps=1000):
    """
    Ajout progressif de bruit
    """
    noisy_image = image.copy().astype(float)

    for t in range(timesteps):
        # Bruit gaussien
        noise = np.random.normal(0, np.sqrt(0.1 * (1 - t/timesteps)), image.shape)
        noisy_image += noise

        # Clamping
        noisy_image = np.clip(noisy_image, 0, 255)

    return noisy_image

def reverse_diffusion(noisy_image, model, timesteps=1000):
    """
    Débruitage avec modèle IA
    """
    image = noisy_image.copy().astype(float)

    for t in range(timesteps-1, -1, -1):
        # Prédiction du bruit
        predicted_noise = model.predict(image, t)

        # Étape de débruitage
        beta = 0.1 * (1 - t/timesteps)
        image -= beta * predicted_noise

        # Ajout de bruit minimal
        if t > 0:
            noise = np.random.normal(0, np.sqrt(beta), image.shape)
            image += noise

    return np.clip(image, 0, 255).astype(np.uint8)
```

### 11.1.2 Espaces latents

**Compression sémantique :**
- Autoencodeurs variationnels (VAE) pour la compression
- Espace latent de dimension réduite (4×64×64 pour Stable Diffusion)
- Navigation dans l'espace latent pour la génération

```python
def encode_to_latent(image, vae_model):
    """
    Encode une image dans l'espace latent
    """
    # Normalisation [-1, 1]
    normalized = (image.astype(float) / 127.5) - 1

    # Encoding
    latent = vae_model.encoder.predict(normalized[None, ...])

    return latent

def decode_from_latent(latent, vae_model):
    """
    Décode depuis l'espace latent vers l'image
    """
    # Decoding
    decoded = vae_model.decoder.predict(latent)

    # Dénormalisation [0, 255]
    image = ((decoded[0] + 1) * 127.5).astype(np.uint8)

    return image
```

### 11.1.3 Attention mechanisms

**Attention croisée texte-image :**
```python
def cross_attention_mechanism(text_embedding, image_latent):
    """
    Mécanisme d'attention pour lier texte et image
    """
    # Embeddings textuels
    text_tokens = tokenize_and_embed(text)

    # Attention entre texte et image
    attention_weights = compute_attention_weights(text_tokens, image_latent)

    # Application pondérée
    attended_latent = apply_attention(image_latent, attention_weights, text_tokens)

    return attended_latent
```

---

## 11.2 Prompting colorimétrique

### 11.2.1 Vocabulaire des couleurs

**Noms de couleurs basiques :**
```python
# Palette de couleurs de base pour les prompts
basic_colors = {
    'red': '#FF0000', 'blue': '#0000FF', 'green': '#00FF00',
    'yellow': '#FFFF00', 'orange': '#FFA500', 'purple': '#800080',
    'pink': '#FFC0CB', 'brown': '#A52A2A', 'gray': '#808080',
    'black': '#000000', 'white': '#FFFFFF', 'cyan': '#00FFFF',
    'magenta': '#FF00FF', 'lime': '#00FF00', 'maroon': '#800000',
    'navy': '#000080', 'olive': '#808000', 'teal': '#008080'
}
```

**Descripteurs avancés :**
```python
# Descripteurs de qualité colorimétrique
color_descriptors = {
    'saturation': ['vibrant', 'saturé', 'éclatant', 'terne', 'pâle', 'pastel'],
    'luminance': ['lumineux', 'clair', 'sombre', 'foncé', 'brillant', 'mat'],
    'temperature': ['chaud', 'froid', 'neutre', 'doré', 'bleuté'],
    'texture': ['nacré', 'métallique', 'brillant', 'mat', 'velouté', 'cristallin']
}
```

### 11.2.2 Techniques de prompting

**Prompts spécifiques :**
```python
# Exemples de prompts couleur
color_prompts = {
    'simple': "a red apple on a white table",
    'detailed': "a vibrant crimson apple with glossy skin on a pristine white ceramic table",
    'atmospheric': "a red apple in warm golden sunlight, casting soft shadows on the table",
    'stylistic': "a red apple in the style of Renaissance painting, rich colors and dramatic lighting",
    'contextual': "a red apple in a modern minimalist kitchen with white marble countertops"
}
```

**Composition avec couleurs :**
```python
def compose_color_prompt(subject, colors, style="", mood=""):
    """
    Compose un prompt avec des spécifications colorimétriques
    """
    prompt = f"a {subject}"

    # Ajout des couleurs principales
    if colors['primary']:
        prompt += f" with {colors['primary']} color scheme"

    # Couleurs spécifiques
    if colors['accent']:
        prompt += f", accented with {colors['accent']}"

    # Qualité des couleurs
    if colors['quality']:
        prompt += f", {colors['quality']} colors"

    # Style artistique
    if style:
        prompt += f", in {style} style"

    # Ambiance
    if mood:
        prompt += f", {mood} mood"

    return prompt
```

### 11.2.3 Contrôle des palettes

**Spécification de palette :**
```python
def palette_based_prompting(palette_colors, theme=""):
    """
    Génère un prompt basé sur une palette de couleurs
    """
    # Conversion hex → noms
    color_names = [hex_to_color_name(hex_color) for hex_color in palette_colors]

    # Composition du prompt
    if theme:
        prompt = f"a {theme} scene"
    else:
        prompt = "a beautiful scene"

    # Intégration de la palette
    if len(color_names) == 1:
        prompt += f" dominated by {color_names[0]}"
    elif len(color_names) == 2:
        prompt += f" featuring {color_names[0]} and {color_names[1]} colors"
    else:
        prompt += f" with a color palette of {', '.join(color_names[:-1])} and {color_names[-1]}"

    # Ajout de variations
    prompt += ", rich textures, dramatic lighting, highly detailed"

    return prompt
```

---

## 11.3 Contrôle fin des couleurs

### 11.3.1 Paramètres de couleur dans les modèles

**Stable Diffusion avec color control :**
```python
def generate_with_color_control(prompt, color_map, strength=0.8):
    """
    Génération avec contrôle des couleurs
    """
    # Initialisation avec prompt
    latent = initialize_from_prompt(prompt)

    # Application de la color map
    for region, color in color_map.items():
        # Masque de région
        mask = create_region_mask(region)

        # Injection de couleur
        colored_latent = inject_color_in_latent(latent, mask, color)

        # Fusion
        latent = blend_latents(latent, colored_latent, mask, strength)

    # Génération finale
    image = decode_from_latent(latent, vae_model)

    return image
```

### 11.3.2 Inpainting colorimétrique

**Correction et modification :**
```python
def color_inpainting(image, mask, target_color, prompt=""):
    """
    Modification colorimétrique par inpainting
    """
    # Masque des zones à modifier
    masked_image = apply_mask(image, mask)

    # Prompt pour la colorisation
    if not prompt:
        prompt = f"uniform {target_color} color, seamless, high quality"

    # Inpainting avec diffusion
    inpainted = diffusion_inpainting_model.predict(masked_image, mask, prompt)

    # Fusion avec l'image originale
    result = blend_with_mask(image, inpainted, mask, blend_mode='normal')

    return result
```

### 11.3.3 Color transfer IA

**Transfert de palette :**
```python
def ai_color_transfer(source_image, reference_palette, style_strength=0.7):
    """
    Transfert de palette avec IA
    """
    # Extraction des caractéristiques de couleur
    source_colors = extract_color_features(source_image)
    target_colors = extract_color_features(reference_palette)

    # Mapping colorimétrique
    color_mapping = learn_color_mapping(source_colors, target_colors)

    # Application du mapping
    transferred = apply_color_mapping(source_image, color_mapping)

    # Amélioration stylistique
    if style_strength > 0:
        prompt = f"apply {reference_palette} color scheme, {style_strength} strength"
        enhanced = style_enhancement_model.predict(transferred, prompt)
        result = blend_images(transferred, enhanced, style_strength)
    else:
        result = transferred

    return result
```

---

## 11.4 Styles artistiques et couleurs

### 11.4.1 Mouvements artistiques

**Palette par mouvement :**
```python
# Palettes caractéristiques des mouvements artistiques
art_movements = {
    'impressionism': {
        'colors': ['#FFE4B5', '#87CEEB', '#98FB98', '#F0E68C', '#FFB6C1'],
        'prompt': "impressionist style, loose brushstrokes, light and color studies"
    },
    'expressionism': {
        'colors': ['#FF4500', '#8B0000', '#000080', '#FF1493', '#FFD700'],
        'prompt': "expressionist style, bold colors, emotional intensity, distorted forms"
    },
    'pop_art': {
        'colors': ['#FF1493', '#00FFFF', '#FFFF00', '#FF4500', '#000000'],
        'prompt': "pop art style, bold colors, graphic, commercial aesthetic"
    },
    'minimalism': {
        'colors': ['#FFFFFF', '#000000', '#808080', '#F5F5F5'],
        'prompt': "minimalist style, clean lines, monochromatic, simple forms"
    }
}
```

### 11.4.2 Génération stylisée

**Prompting stylistique :**
```python
def generate_stylized_image(subject, art_style, color_emphasis=""):
    """
    Génère une image dans un style artistique spécifique
    """
    # Prompt de base
    prompt = f"a {subject} in {art_style} style"

    # Ajout de l'emphasis colorimétrique
    if color_emphasis:
        prompt += f", {color_emphasis} color palette"

    # Descripteurs stylistiques spécifiques
    style_descriptors = art_movements[art_style]['prompt']
    prompt += f", {style_descriptors}"

    # Paramètres techniques
    prompt += ", high quality, detailed, professional artwork"

    return generate_image(prompt)
```

### 11.4.3 Fusion de styles

**Interpolation stylistique :**
```python
def blend_art_styles(style1, style2, alpha=0.5):
    """
    Mélange deux styles artistiques
    """
    # Interpolation des palettes
    palette1 = art_movements[style1]['colors']
    palette2 = art_movements[style2]['colors']

    blended_palette = []
    for color1, color2 in zip(palette1, palette2):
        # Interpolation dans l'espace LAB
        lab1 = hex_to_lab(color1)
        lab2 = hex_to_lab(color2)
        blended_lab = lab1 * (1-alpha) + lab2 * alpha
        blended_palette.append(lab_to_hex(blended_lab))

    # Prompt mélangé
    prompt1 = art_movements[style1]['prompt']
    prompt2 = art_movements[style2]['prompt']

    blended_prompt = f"blend of {style1} and {style2}, mixed techniques, {alpha} influence"

    return blended_palette, blended_prompt
```

---

## 11.5 Techniques avancées de contrôle

### 11.5.1 Negative prompting

**Exclusion de couleurs :**
```python
def negative_color_prompting(positive_prompt, unwanted_colors):
    """
    Prompting négatif pour éviter certaines couleurs
    """
    # Prompt positif
    prompt = positive_prompt

    # Ajout des couleurs à éviter
    negative_colors = ", ".join(unwanted_colors)
    negative_prompt = f"avoid {negative_colors}, muted colors, grayscale"

    # Génération avec prompt négatif
    image = generate_with_negative_prompt(prompt, negative_prompt)

    return image
```

### 11.5.2 Weighting des tokens

**Pondération des couleurs :**
```python
def weighted_color_prompting(subject, color_weights):
    """
    Prompting avec pondération des couleurs
    """
    prompt = f"a {subject} with"

    # Ajout des couleurs pondérées
    weighted_colors = []
    for color, weight in color_weights.items():
        weighted_colors.append(f"({color}:{weight})")

    prompt += " " + " ".join(weighted_colors)

    # Paramètres techniques
    prompt += ", high quality, detailed, professional"

    return prompt
```

### 11.5.3 Composition spatiale

**Layout colorimétrique :**
```python
def spatial_color_prompting(layout_description, color_zones):
    """
    Prompting avec spécification spatiale des couleurs
    """
    prompt = f"an image with {layout_description}, where"

    # Description des zones colorées
    zone_descriptions = []
    for zone, color in color_zones.items():
        zone_descriptions.append(f"{zone} is {color}")

    prompt += ", ".join(zone_descriptions)

    # Cohérence et qualité
    prompt += ", seamless composition, harmonious colors, high quality"

    return prompt
```

---

## 11.6 Applications créatives

### 11.6.1 Design de palettes

**Génération de palettes IA :**
```python
def generate_ai_palette(mood, n_colors=5, style="modern"):
    """
    Génère une palette avec l'aide de l'IA
    """
    # Prompt pour la palette
    palette_prompt = f"a {mood} color palette for {style} design, {n_colors} harmonious colors"

    # Génération d'image de référence
    reference_image = generate_image(palette_prompt + ", color swatches")

    # Extraction des couleurs
    palette = extract_palette_from_image(reference_image, n_colors)

    # Validation harmonique
    harmony_score = evaluate_palette_harmony(palette)

    return palette, harmony_score
```

### 11.6.2 Branding et identité visuelle

**Génération de logos :**
```python
def generate_brand_colors(brand_name, brand_values, industry):
    """
    Génère des couleurs de marque avec IA
    """
    # Prompt de marque
    brand_prompt = f"color palette for {brand_name}, {industry} industry, values: {brand_values}"

    # Génération de variations
    variations = []
    for style in ['modern', 'classic', 'bold', 'elegant']:
        prompt = f"{brand_prompt}, {style} style, professional, memorable"
        palette = generate_ai_palette_from_prompt(prompt)
        variations.append({'style': style, 'palette': palette})

    # Sélection de la meilleure
    best_palette = select_best_palette(variations, brand_values)

    return best_palette
```

### 11.6.3 Art génératif

**Variations créatives :**
```python
def generate_color_variations(base_image, variation_types):
    """
    Génère des variations colorimétriques d'une image
    """
    variations = {}

    for variation_type in variation_types:
        if variation_type == 'complementary':
            # Palette complémentaire
            base_palette = extract_palette_from_image(base_image)
            complementary_palette = generate_complementary_palette(base_palette)
            variations['complementary'] = apply_palette(base_image, complementary_palette)

        elif variation_type == 'monochrome':
            # Version monochrome
            variations['monochrome'] = convert_to_monochrome(base_image)

        elif variation_type == 'warm_cool':
            # Variations température
            variations['warm'] = shift_temperature(base_image, 'warm')
            variations['cool'] = shift_temperature(base_image, 'cool')

    return variations
```

---

## 11.7 Évaluation et raffinement

### 11.7.1 Métriques de qualité colorimétrique

**Fidélité au prompt :**
```python
def evaluate_prompt_fidelity(generated_image, prompt):
    """
    Évalue la fidélité d'une image générée au prompt
    """
    # Extraction des couleurs de l'image
    image_colors = extract_dominant_colors(generated_image, 10)

    # Analyse sémantique du prompt
    prompt_colors = extract_colors_from_prompt(prompt)

    # Correspondance
    color_match_score = calculate_color_similarity(image_colors, prompt_colors)

    # Composition et style
    composition_score = evaluate_composition(generated_image)

    # Score global
    fidelity_score = 0.6 * color_match_score + 0.4 * composition_score

    return fidelity_score
```

### 11.7.2 Amélioration itérative

**Boucle de raffinement :**
```python
def iterative_color_improvement(initial_image, target_description, max_iterations=5):
    """
    Améliore itérativement les couleurs d'une image générée
    """
    current_image = initial_image

    for iteration in range(max_iterations):
        # Évaluation actuelle
        current_score = evaluate_prompt_fidelity(current_image, target_description)

        if current_score > 0.8:  # Seuil de satisfaction
            break

        # Identification des problèmes
        issues = identify_color_issues(current_image, target_description)

        # Correction par inpainting
        for issue in issues:
            mask = create_issue_mask(current_image, issue)
            correction_prompt = generate_correction_prompt(target_description, issue)

            current_image = color_inpainting(current_image, mask, issue['target_color'], correction_prompt)

        print(f"Itération {iteration + 1}: Score = {current_score:.3f}")

    return current_image
```

---

## 11.8 Synthèse du chapitre

### Points clés à retenir

1. **Modèles de diffusion** : fondement de la génération IA
2. **Prompting colorimétrique** : techniques pour spécifier les couleurs
3. **Contrôle fin** : paramètres et techniques avancées
4. **Styles artistiques** : palettes et mouvements spécifiques
5. **Applications créatives** : design, branding, art génératif

### Exercice pratique

1. Créez un prompt pour générer une scène avec une palette spécifique
2. Expérimentez avec différents styles artistiques
3. Testez l'impact des descripteurs colorimétriques
4. Évaluez la fidélité entre prompt et résultat

### Questions de réflexion

- Comment l'IA interprète-t-elle les descriptions colorimétriques ?
- Quelles sont les limites du contrôle des couleurs en génération ?
- Comment améliorer la cohérence colorimétrique ?

### Prochain chapitre

Maintenant que nous maîtrisons la génération d'images avec IA, explorons **la théorie des palettes dans Midjourney, DALL·E, et autres outils**.

---

## 📚 Références et lectures complémentaires

- **Stable Diffusion** documentation et papers
- **DALL·E 2** et **DALL·E 3** technical reports
- **Midjourney** style guide et prompting techniques
- Community guides sur Reddit r/StableDiffusion, r/Midjourney

---

*« Les mots deviennent couleurs, les couleurs deviennent mondes. »* - Philosophie du prompting
