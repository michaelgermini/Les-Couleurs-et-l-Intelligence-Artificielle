# 📘 Chapitre 18 : Création d'un générateur d'images colorées avec OpenAI API

## Introduction

L'API OpenAI DALL·E offre des possibilités extraordinaires pour générer des images avec un contrôle précis des couleurs. Dans ce chapitre, nous allons créer un générateur d'images colorées complet, depuis la conception du prompt jusqu'à l'intégration dans une application Python.

Ce chapitre pratique vous guidera à travers l'utilisation de l'API OpenAI pour créer des visualisations colorimétriques personnalisées.

---

## 18.1 Configuration de l'environnement

### 18.1.1 Installation et authentification

**Installation des dépendances :**
```bash
pip install openai requests pillow matplotlib numpy
pip install streamlit  # Pour l'interface web optionnelle
```

**Configuration API :**
```python
import openai
import os

# Configuration de l'API OpenAI
openai.api_key = os.getenv('OPENAI_API_KEY')  # Ou clé directe

# Vérification de la configuration
try:
    models = openai.Model.list()
    print("API configurée correctement")
except Exception as e:
    print(f"Erreur de configuration: {e}")
```

**Structure du projet :**
```python
# Structure du générateur d'images
color_image_generator/
├── config/
│   ├── __init__.py
│   └── settings.py
├── core/
│   ├── __init__.py
│   ├── color_analyzer.py
│   ├── prompt_engineer.py
│   └── image_processor.py
├── api/
│   ├── __init__.py
│   └── openai_client.py
├── generators/
│   ├── __init__.py
│   ├── palette_generator.py
│   ├── style_generator.py
│   └── theme_generator.py
├── utils/
│   ├── __init__.py
│   └── helpers.py
├── examples/
│   └── sample_images/
└── main.py
```

### 18.1.2 Client OpenAI personnalisé

**Wrapper API :**
```python
class OpenAIColorClient:
    """
    Client personnalisé pour la génération d'images colorées avec OpenAI
    """

    def __init__(self, api_key=None, model="dall-e-3"):
        self.client = openai.OpenAI(api_key=api_key)
        self.model = model
        self.default_size = "1024x1024"
        self.default_quality = "standard"

    def generate_image(self, prompt, color_specs=None, style=None, **kwargs):
        """
        Génère une image avec spécifications colorimétriques
        """
        # Enrichissement du prompt avec les couleurs
        if color_specs:
            prompt = self._enhance_prompt_with_colors(prompt, color_specs)

        # Ajout du style
        if style:
            prompt = self._add_style_to_prompt(prompt, style)

        # Paramètres de génération
        generation_params = {
            "model": self.model,
            "prompt": prompt,
            "size": kwargs.get('size', self.default_size),
            "quality": kwargs.get('quality', self.default_quality),
            "n": kwargs.get('n', 1)
        }

        try:
            response = self.client.images.generate(**generation_params)
            return response.data[0].url, response.data[0].revised_prompt
        except Exception as e:
            print(f"Erreur de génération: {e}")
            return None, None

    def _enhance_prompt_with_colors(self, prompt, color_specs):
        """
        Enrichit le prompt avec des spécifications colorimétriques
        """
        enhanced_prompt = prompt

        # Palette principale
        if 'primary_colors' in color_specs:
            colors_desc = ', '.join(color_specs['primary_colors'])
            enhanced_prompt += f", featuring {colors_desc} as the main colors"

        # Couleurs d'accent
        if 'accent_colors' in color_specs:
            accents_desc = ', '.join(color_specs['accent_colors'])
            enhanced_prompt += f", with {accents_desc} accents"

        # Qualité des couleurs
        if 'color_quality' in color_specs:
            enhanced_prompt += f", {color_specs['color_quality']} colors"

        # Harmonie
        if 'harmony' in color_specs:
            enhanced_prompt += f", {color_specs['harmony']} color harmony"

        return enhanced_prompt

    def _add_style_to_prompt(self, prompt, style):
        """
        Ajoute des spécifications de style
        """
        style_descriptions = {
            'photorealistic': 'photorealistic, highly detailed, professional photography',
            'artistic': 'artistic style, creative composition, expressive colors',
            'minimalist': 'minimalist design, clean composition, simple colors',
            'vibrant': 'vibrant colors, high saturation, energetic composition',
            'vintage': 'vintage style, retro colors, nostalgic atmosphere',
            'modern': 'modern design, contemporary colors, sleek composition'
        }

        if style in style_descriptions:
            prompt += f", {style_descriptions[style]}"

        return prompt
```

---

## 18.2 Analyseur de couleurs

### 18.2.1 Extraction de palettes d'images

**Analyseur intelligent :**
```python
class ColorAnalyzer:
    """
    Analyseur de couleurs pour extraction et classification
    """

    def __init__(self):
        self.color_names = self._load_color_names()

    def _load_color_names(self):
        """
        Charge une base de données de noms de couleurs
        """
        # Base de données étendue de couleurs
        color_database = {
            'red': ['#FF0000', '#DC143C', '#B22222', '#FF6347', '#CD5C5C'],
            'blue': ['#0000FF', '#4169E1', '#1E90FF', '#00BFFF', '#87CEEB'],
            'green': ['#00FF00', '#32CD32', '#228B22', '#90EE90', '#98FB98'],
            'yellow': ['#FFFF00', '#FFD700', '#FFA500', '#F0E68C', '#FFE4B5'],
            'purple': ['#800080', '#8A2BE2', '#9370DB', '#DDA0DD', '#E6E6FA'],
            'orange': ['#FFA500', '#FF8C00', '#FF6347', '#FF4500', '#FFDAB9'],
            'pink': ['#FFC0CB', '#FF69B4', '#FF1493', '#DC143C', '#FFB6C1'],
            'brown': ['#A52A2A', '#8B4513', '#D2691E', '#CD853F', '#F4A460'],
            'gray': ['#808080', '#A9A9A9', '#C0C0C0', '#D3D3D3', '#F5F5F5'],
            'black': ['#000000', '#2F2F2F', '#696969', '#808080'],
            'white': ['#FFFFFF', '#F8F8FF', '#F5F5F5', '#FFFAFA']
        }
        return color_database

    def extract_palette_from_image(self, image_path, n_colors=5, method='kmeans'):
        """
        Extrait une palette de couleurs d'une image
        """
        # Chargement de l'image
        image = cv2.imread(image_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        if method == 'kmeans':
            return self._kmeans_extraction(image, n_colors)
        elif method == 'dominant':
            return self._dominant_color_extraction(image, n_colors)
        elif method == 'histogram':
            return self._histogram_extraction(image, n_colors)

    def _kmeans_extraction(self, image, n_colors):
        """
        Extraction par clustering K-Means
        """
        pixels = image.reshape(-1, 3)

        # Conversion LAB pour distance perceptuelle
        lab_pixels = []
        for pixel in pixels:
            lab = self.rgb_to_lab(pixel)
            lab_pixels.append(lab)
        pixels = np.array(lab_pixels)

        # Clustering
        kmeans = KMeans(n_clusters=n_colors, random_state=42)
        labels = kmeans.fit_predict(pixels)
        centers = kmeans.cluster_centers_

        # Conversion RGB et tri
        palette_rgb = []
        for center in centers:
            rgb = self.lab_to_rgb_approx(center)
            palette_rgb.append(rgb)

        # Tri par luminance
        luminance_order = [0.299*c[0] + 0.587*c[1] + 0.114*c[2] for c in palette_rgb]
        sorted_indices = np.argsort(luminance_order)[::-1]
        sorted_palette = np.array(palette_rgb)[sorted_indices]

        return sorted_palette.astype(int)

    def classify_colors(self, rgb_colors):
        """
        Classifie les couleurs dans des catégories
        """
        classifications = []

        for rgb in rgb_colors:
            hex_color = self.rgb_to_hex(rgb)
            closest_name = self.find_closest_color_name(rgb)

            classifications.append({
                'rgb': rgb,
                'hex': hex_color,
                'name': closest_name,
                'category': self.categorize_color(rgb)
            })

        return classifications

    def find_closest_color_name(self, rgb):
        """
        Trouve le nom de couleur le plus proche
        """
        min_distance = float('inf')
        closest_name = 'unknown'

        for category, hex_colors in self.color_names.items():
            for hex_color in hex_colors:
                # Conversion hex → RGB
                color_rgb = self.hex_to_rgb(hex_color)

                # Distance euclidienne
                distance = np.linalg.norm(np.array(rgb) - np.array(color_rgb))

                if distance < min_distance:
                    min_distance = distance
                    closest_name = category

        return closest_name
```

### 18.2.2 Conversion d'espaces

**Utilitaires de conversion :**
```python
def rgb_to_lab(rgb):
    """
    Conversion RGB vers LAB précise
    """
    # Normalisation
    rgb = np.array(rgb) / 255.0

    # Matrice XYZ
    matrix = np.array([
        [0.4124, 0.3576, 0.1805],
        [0.2126, 0.7152, 0.0722],
        [0.0193, 0.1192, 0.9505]
    ])

    # Correction gamma
    rgb = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)

    # RGB → XYZ
    xyz = np.dot(rgb, matrix.T)

    # Référence D65
    xyz_ref = np.array([0.95047, 1.0, 1.08883])
    xyz = xyz / xyz_ref

    # XYZ → LAB
    def f(t):
        return np.where(t > 0.008856, t ** (1/3), (7.787 * t) + (16/116))

    fx, fy, fz = f(xyz[0]), f(xyz[1]), f(xyz[2])

    L = 116 * fy - 16
    a = 500 * (fx - fy)
    b = 200 * (fy - fz)

    return np.array([L, a, b])

def lab_to_rgb_approx(lab):
    """
    Conversion LAB vers RGB approximative
    """
    L, a, b = lab

    # LAB → XYZ
    fy = (L + 16) / 116
    fx = a / 500 + fy
    fz = fy - b / 200

    def f_inv(t):
        return np.where(t > 0.206893, t ** 3, (t - 16/116) / 7.787)

    x = f_inv(fx) * 0.95047
    y = f_inv(fy)
    z = f_inv(fz) * 1.08883

    # XYZ → RGB
    matrix_inv = np.array([
        [3.2406, -1.5372, -0.4986],
        [-0.9689, 1.8758, 0.0415],
        [0.0557, -0.2040, 1.0570]
    ])

    rgb = np.dot([x, y, z], matrix_inv.T)

    # Correction gamma inverse
    rgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * (rgb ** (1/2.4)) - 0.055)

    return np.clip(rgb * 255, 0, 255).astype(int)

def hex_to_rgb(hex_color):
    """Convertit hex vers RGB"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb):
    """Convertit RGB vers hex"""
    return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2]))
```

---

## 18.3 Générateur de prompts intelligent

### 18.3.1 Ingénierie de prompts

**Prompt engineer avancé :**
```python
class PromptEngineer:
    """
    Génère des prompts optimisés pour la génération d'images colorées
    """

    def __init__(self):
        self.color_templates = self._load_color_templates()
        self.style_templates = self._load_style_templates()

    def _load_color_templates(self):
        """
        Charge les templates pour différents types de palettes
        """
        return {
            'monochrome': [
                "monochromatic {color} palette, various shades and tones",
                "single color scheme dominated by {color}, subtle variations",
                "monochrome composition in {color}, different brightness levels"
            ],
            'complementary': [
                "{color1} and {color2} complementary colors, high contrast",
                "opposite colors {color1} and {color2}, vibrant and striking",
                "complementary palette of {color1} and {color2}, dynamic composition"
            ],
            'analogous': [
                "{color1}, {color2}, and {color3} harmonious colors",
                "analogous color scheme with {color1}, {color2}, {color3}",
                "adjacent colors {color1}, {color2}, {color3}, peaceful harmony"
            ],
            'triadic': [
                "triadic color harmony with {color1}, {color2}, {color3}",
                "three equally spaced colors: {color1}, {color2}, {color3}",
                "balanced triangle of {color1}, {color2}, {color3} colors"
            ]
        }

    def generate_color_prompt(self, colors, subject, style=None, mood=None):
        """
        Génère un prompt colorimétrique optimisé
        """
        # Classification des couleurs
        color_classifications = self.color_analyzer.classify_colors(colors)

        # Sélection du template selon le nombre de couleurs
        n_colors = len(colors)
        if n_colors == 1:
            template_type = 'monochrome'
        elif n_colors == 2:
            template_type = 'complementary'
        elif n_colors == 3:
            template_type = 'triadic'
        else:
            template_type = 'analogous'

        # Génération du prompt
        color_names = [c['name'] for c in color_classifications]
        template = np.random.choice(self.color_templates[template_type])

        prompt = template.format(**{
            'color': color_names[0],
            'color1': color_names[0] if len(color_names) > 0 else 'red',
            'color2': color_names[1] if len(color_names) > 1 else 'blue',
            'color3': color_names[2] if len(color_names) > 2 else 'yellow'
        })

        # Ajout du sujet
        prompt = f"{prompt}, featuring {subject}"

        # Ajout du style
        if style:
            prompt += f", {style} style"

        # Ajout de l'ambiance
        if mood:
            prompt += f", {mood} atmosphere"

        # Qualité et détails
        prompt += ", high quality, detailed, professional, vibrant colors"

        return prompt

    def optimize_prompt_for_dalle(self, prompt):
        """
        Optimise un prompt pour DALL·E
        """
        # Techniques d'optimisation DALL·E
        optimizations = [
            # Spécificité
            lambda p: p.replace('colors', 'specific color palette'),
            # Détails techniques
            lambda p: p + ", 8k resolution, highly detailed, sharp focus",
            # Composition
            lambda p: p + ", well composed, balanced layout",
            # Éclairage
            lambda p: p + ", professional lighting, beautiful colors"
        ]

        optimized = prompt
        for optimization in optimizations:
            optimized = optimization(optimized)

        return optimized
```

### 18.3.2 Templates spécialisés

**Templates par usage :**
```python
def generate_specialized_prompts(subject, use_case):
    """
    Génère des prompts spécialisés selon l'usage
    """
    specialized_templates = {
        'branding': [
            "professional logo design for {subject}, clean and modern",
            "brand identity for {subject}, sophisticated color scheme",
            "corporate design for {subject}, elegant and memorable"
        ],
        'advertising': [
            "eye-catching advertisement for {subject}, bold colors",
            "compelling marketing image for {subject}, vibrant palette",
            "persuasive visual for {subject}, striking composition"
        ],
        'art': [
            "artistic interpretation of {subject}, creative colors",
            "fine art representation of {subject}, expressive palette",
            "gallery-worthy image of {subject}, sophisticated colors"
        ],
        'product': [
            "product showcase for {subject}, appealing colors",
            "commercial photography of {subject}, attractive palette",
            "product design for {subject}, modern and clean"
        ],
        'nature': [
            "natural scene featuring {subject}, organic colors",
            "environmental image of {subject}, earth tone palette",
            "organic composition with {subject}, natural harmony"
        ]
    }

    if use_case in specialized_templates:
        template = np.random.choice(specialized_templates[use_case])
        return template.format(subject=subject)

    return f"high quality image of {subject}, beautiful colors"
```

---

## 18.4 Générateurs spécialisés

### 18.4.1 Générateur de palettes

**Générateur de palettes IA :**
```python
class PaletteGenerator:
    """
    Génère des palettes de couleurs avec l'IA
    """

    def __init__(self, openai_client):
        self.client = openai_client
        self.color_analyzer = ColorAnalyzer()

    def generate_palette_from_description(self, description, n_colors=5):
        """
        Génère une palette basée sur une description textuelle
        """
        # Prompt pour la génération de palette
        palette_prompt = f"""
        Create a color palette for: {description}
        Generate {n_colors} harmonious colors in hex format.
        Consider color theory, harmony, and visual appeal.
        Return only the hex colors separated by commas.
        """

        try:
            response = self.client.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": palette_prompt}]
            )

            # Extraction des couleurs hex
            hex_colors = self._parse_hex_colors(response.choices[0].message.content)

            # Conversion RGB
            rgb_colors = [self.color_analyzer.hex_to_rgb(hex_color) for hex_color in hex_colors]

            return np.array(rgb_colors)

        except Exception as e:
            print(f"Erreur génération palette: {e}")
            # Fallback : palette harmonieuse aléatoire
            return self._generate_fallback_palette(n_colors)

    def _parse_hex_colors(self, text):
        """
        Extrait les couleurs hex d'un texte
        """
        import re
        hex_pattern = r'#[0-9A-Fa-f]{6}'
        matches = re.findall(hex_pattern, text)

        return matches[:5] if len(matches) >= 5 else matches

    def _generate_fallback_palette(self, n_colors):
        """
        Génère une palette de fallback
        """
        # Palette harmonieuse par défaut
        base_hue = np.random.uniform(0, 360)
        palette = []

        for i in range(n_colors):
            hue = (base_hue + i * 360 / n_colors) % 360
            saturation = 0.6 + np.random.uniform(-0.1, 0.1)
            luminance = 0.5 + np.random.uniform(-0.2, 0.2)

            rgb = colorsys.hsv_to_rgb(hue/360, saturation, luminance)
            palette.append([int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255)])

        return np.array(palette)
```

### 18.4.2 Générateur thématique

**Génération par thèmes :**
```python
class ThemeGenerator:
    """
    Génère des images basées sur des thèmes colorimétriques
    """

    def __init__(self, openai_client, prompt_engineer):
        self.client = openai_client
        self.prompt_engineer = prompt_engineer

    def generate_seasonal_images(self, season, subject):
        """
        Génère des images selon les saisons
        """
        seasonal_themes = {
            'spring': {
                'colors': ['#98FB98', '#FFB6C1', '#87CEEB', '#F0E68C'],
                'mood': 'fresh, renewal, growth',
                'prompt': 'spring theme, fresh colors, blooming, renewal'
            },
            'summer': {
                'colors': ['#FF6347', '#FFD700', '#00BFFF', '#32CD32'],
                'mood': 'vibrant, energetic, sunny',
                'prompt': 'summer theme, bright colors, energetic, sunny'
            },
            'autumn': {
                'colors': ['#D2691E', '#CD853F', '#8B4513', '#FFD700'],
                'mood': 'warm, cozy, harvest',
                'prompt': 'autumn theme, warm colors, cozy, harvest'
            },
            'winter': {
                'colors': ['#F8F8FF', '#4682B4', '#708090', '#2F4F4F'],
                'mood': 'cool, serene, crystalline',
                'prompt': 'winter theme, cool colors, serene, crystalline'
            }
        }

        if season in seasonal_themes:
            theme = seasonal_themes[season]

            # Génération du prompt
            prompt = self.prompt_engineer.generate_color_prompt(
                [self.color_analyzer.hex_to_rgb(c) for c in theme['colors']],
                subject,
                style='photorealistic',
                mood=theme['mood']
            )

            # Génération de l'image
            image_url, revised_prompt = self.client.generate_image(
                prompt,
                color_specs={
                    'primary_colors': theme['colors'][:3],
                    'accent_colors': theme['colors'][3:],
                    'color_quality': 'vibrant and natural'
                }
            )

            return image_url, revised_prompt

    def generate_emotional_images(self, emotion, subject):
        """
        Génère des images basées sur des émotions
        """
        emotional_themes = {
            'joy': {
                'colors': ['#FFD700', '#FFA500', '#FF69B4', '#00FF00'],
                'mood': 'happy, uplifting, bright',
                'prompt': 'joyful theme, bright cheerful colors, happy atmosphere'
            },
            'calm': {
                'colors': ['#87CEEB', '#98FB98', '#F0F8FF', '#DDA0DD'],
                'mood': 'peaceful, serene, tranquil',
                'prompt': 'calm theme, soothing colors, peaceful atmosphere'
            },
            'energy': {
                'colors': ['#FF0000', '#FF4500', '#FFD700', '#FF1493'],
                'mood': 'dynamic, powerful, intense',
                'prompt': 'energetic theme, bold colors, dynamic atmosphere'
            },
            'melancholy': {
                'colors': ['#4682B4', '#708090', '#2F4F4F', '#800080'],
                'mood': 'reflective, somber, introspective',
                'prompt': 'melancholic theme, muted colors, contemplative atmosphere'
            }
        }

        if emotion in emotional_themes:
            theme = emotional_themes[emotion]

            prompt = self.prompt_engineer.generate_color_prompt(
                [self.color_analyzer.hex_to_rgb(c) for c in theme['colors']],
                subject,
                style='artistic',
                mood=theme['mood']
            )

            image_url, revised_prompt = self.client.generate_image(
                prompt,
                color_specs={
                    'primary_colors': theme['colors'],
                    'harmony': 'emotional',
                    'color_quality': 'expressive'
                }
            )

            return image_url, revised_prompt
```

---

## 18.5 Interface et intégration

### 18.5.1 Application Streamlit

**Interface web complète :**
```python
def create_streamlit_app():
    """
    Crée une interface Streamlit pour le générateur d'images
    """
    import streamlit as st

    st.title("🎨 Générateur d'Images Colorées IA")
    st.markdown("Générez des images personnalisées avec des palettes de couleurs spécifiques")

    # Configuration
    st.sidebar.header("Configuration")

    # Clé API
    api_key = st.sidebar.text_input("Clé API OpenAI", type="password")
    if not api_key:
        st.warning("Veuillez entrer votre clé API OpenAI")
        return

    # Paramètres de génération
    model = st.sidebar.selectbox("Modèle", ["dall-e-3", "dall-e-2"])
    size = st.sidebar.selectbox("Taille", ["1024x1024", "1024x1792", "1792x1024"])
    quality = st.sidebar.selectbox("Qualité", ["standard", "hd"])

    # Sujet
    st.header("🎯 Description de l'image")
    subject = st.text_area("Décrivez ce que vous voulez générer",
                          "un paysage paisible au coucher du soleil")

    # Palette de couleurs
    st.header("🎨 Palette de couleurs")

    # Méthodes de spécification
    color_method = st.radio("Comment spécifier les couleurs ?",
                           ["Description textuelle", "Couleurs hexadécimales", "Thème prédéfini"])

    if color_method == "Description textuelle":
        color_description = st.text_area("Description des couleurs",
                                       "bleu et orange complémentaires")
    elif color_method == "Couleurs hexadécimales":
        hex_colors = st.text_area("Couleurs hex (une par ligne)",
                                "#FF6B6B\n#4ECDC4\n#45B7D1\n#96CEB4\n#FECA57")
        color_description = hex_colors
    else:  # Thème prédéfini
        theme = st.selectbox("Thème",
                            ["printemps", "été", "automne", "hiver",
                             "joyeux", "calme", "énergique", "mélancolique"])
        color_description = f"thème {theme}"

    # Style
    style = st.selectbox("Style artistique",
                        ["photorealistic", "artistic", "modern", "vintage", "minimalist"])

    # Génération
    if st.button("🚀 Générer l'image", type="primary"):
        with st.spinner("Génération en cours..."):
            # Initialisation du client
            client = OpenAIColorClient(api_key=api_key, model=model)

            # Génération
            image_url, revised_prompt = client.generate_image(
                subject,
                color_specs={'description': color_description},
                style=style,
                size=size,
                quality=quality
            )

            if image_url:
                # Affichage
                st.success("Image générée avec succès !")

                # Image
                st.image(image_url, caption="Image générée")

                # Prompt révisé
                with st.expander("Prompt optimisé par DALL·E"):
                    st.text(revised_prompt)

                # Extraction de palette
                if st.button("Extraire la palette de couleurs"):
                    # Téléchargement et analyse
                    import requests
                    from io import BytesIO

                    response = requests.get(image_url)
                    img = Image.open(BytesIO(response.content))

                    # Conversion pour OpenCV
                    img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

                    # Extraction de palette
                    analyzer = ColorAnalyzer()
                    palette = analyzer.extract_palette_from_image(img_cv, n_colors=5)

                    # Affichage
                    st.subheader("🎨 Palette extraite")
                    display_palette(palette)

            else:
                st.error("Erreur lors de la génération de l'image")

    # Historique des génération
    if 'history' not in st.session_state:
        st.session_state.history = []

    if st.button("💾 Sauvegarder dans l'historique"):
        st.session_state.history.append({
            'subject': subject,
            'colors': color_description,
            'style': style,
            'timestamp': pd.Timestamp.now()
        })

    # Affichage de l'historique
    if st.session_state.history:
        st.header("📚 Historique")
        for i, item in enumerate(reversed(st.session_state.history[-5:])):  # 5 dernières
            with st.expander(f"Génération {len(st.session_state.history)-i} - {item['timestamp']}"):
                st.text(f"Sujet: {item['subject']}")
                st.text(f"Couleurs: {item['colors']}")
                st.text(f"Style: {item['style']}")

if __name__ == "__main__":
    create_streamlit_app()
```

### 18.5.2 Intégration API REST

**API Flask pour intégration :**
```python
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Pour les requêtes cross-origin

@app.route('/generate', methods=['POST'])
def generate_image():
    """
    Endpoint pour la génération d'images colorées
    """
    data = request.json

    # Validation des paramètres
    required_fields = ['prompt', 'api_key']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Paramètres manquants'}), 400

    try:
        # Initialisation du client
        client = OpenAIColorClient(api_key=data['api_key'])

        # Paramètres optionnels
        color_specs = data.get('color_specs', {})
        style = data.get('style', 'photorealistic')
        size = data.get('size', '1024x1024')
        quality = data.get('quality', 'standard')

        # Génération
        image_url, revised_prompt = client.generate_image(
            data['prompt'],
            color_specs=color_specs,
            style=style,
            size=size,
            quality=quality
        )

        if image_url:
            return jsonify({
                'success': True,
                'image_url': image_url,
                'revised_prompt': revised_prompt
            })
        else:
            return jsonify({'error': 'Erreur de génération'}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze_colors():
    """
    Endpoint pour l'analyse de couleurs d'une image
    """
    if 'image' not in request.files:
        return jsonify({'error': 'Aucune image fournie'}), 400

    try:
        # Chargement de l'image
        image_file = request.files['image']
        image = Image.open(image_file)

        # Conversion OpenCV
        image_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

        # Analyse
        analyzer = ColorAnalyzer()
        palette = analyzer.extract_palette_from_image(image_cv, n_colors=5)
        classifications = analyzer.classify_colors(palette)

        # Réponse
        return jsonify({
            'success': True,
            'palette': [rgb_to_hex(color) for color in palette],
            'classifications': classifications,
            'dominant_color': rgb_to_hex(palette[0])
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

---

## 18.6 Applications avancées

### 18.6.1 Batch generation

**Génération en lot :**
```python
def batch_image_generation(descriptions, color_specs_list, output_dir="generated_images"):
    """
    Génère un lot d'images avec différentes spécifications
    """
    # Création du répertoire de sortie
    os.makedirs(output_dir, exist_ok=True)

    results = []

    for i, (description, color_specs) in enumerate(zip(descriptions, color_specs_list)):
        print(f"Génération {i+1}/{len(descriptions)}: {description}")

        # Génération
        image_url, revised_prompt = client.generate_image(
            description,
            color_specs=color_specs,
            style='photorealistic'
        )

        if image_url:
            # Téléchargement
            import requests
            response = requests.get(image_url)
            image = Image.open(BytesIO(response.content))

            # Sauvegarde
            filename = f"{output_dir}/image_{i+1:03d}.png"
            image.save(filename)

            results.append({
                'index': i+1,
                'description': description,
                'color_specs': color_specs,
                'image_path': filename,
                'revised_prompt': revised_prompt
            })

        # Pause pour respecter les limites de l'API
        time.sleep(1)

    # Rapport de génération
    report_path = f"{output_dir}/generation_report.json"
    with open(report_path, 'w') as f:
        json.dump(results, f, indent=2)

    return results
```

### 18.6.2 Variation et évolution

**Génération de variations :**
```python
def generate_image_variations(base_image_url, variation_types, n_variations=3):
    """
    Génère des variations d'une image de base
    """
    # Téléchargement de l'image de base
    import requests
    response = requests.get(base_image_url)
    base_image = Image.open(BytesIO(response.content))

    variations = {}

    for variation_type in variation_types:
        variation_prompts = []

        if variation_type == 'color':
            # Variations colorimétriques
            variation_prompts = [
                "same composition, warmer colors",
                "same composition, cooler colors",
                "same composition, more vibrant colors",
                "same composition, pastel colors"
            ]
        elif variation_type == 'style':
            # Variations stylistiques
            variation_prompts = [
                "same subject, impressionist style",
                "same subject, minimalist style",
                "same subject, pop art style",
                "same subject, vintage style"
            ]
        elif variation_type == 'mood':
            # Variations d'ambiance
            variation_prompts = [
                "same composition, serene atmosphere",
                "same composition, dramatic mood",
                "same composition, joyful feeling",
                "same composition, mysterious ambiance"
            ]

        # Génération des variations
        variation_images = []
        for prompt in variation_prompts[:n_variations]:
            image_url, revised_prompt = client.generate_image(
                prompt,
                style='artistic'
            )

            if image_url:
                variation_images.append({
                    'url': image_url,
                    'prompt': revised_prompt
                })

        variations[variation_type] = variation_images

    return variations
```

---

## 18.7 Synthèse du chapitre

### Points clés à retenir

1. **API OpenAI** : configuration et utilisation pour génération d'images
2. **Analyse de couleurs** : extraction et classification automatiques
3. **Prompt engineering** : techniques d'optimisation pour DALL·E
4. **Générateurs spécialisés** : palettes, thèmes, styles
5. **Intégration** : interfaces web, API REST, applications

### Exercice pratique

1. Créez un générateur d'images simple avec l'API OpenAI
2. Implémentez l'extraction de palette d'images générées
3. Développez une interface de génération par thèmes
4. Générez un lot d'images avec variations

### Questions de réflexion

- Comment optimiser les prompts pour des résultats cohérents ?
- Quelles sont les limites éthiques de la génération d'images ?
- Comment intégrer l'IA dans un workflow créatif professionnel ?

### Prochain chapitre

Maintenant que nous maîtrisons la génération d'images avec OpenAI, explorons **l'utilisation de l'IA pour analyser les émotions d'une palette**.

---

## 📚 Références et lectures complémentaires

- **OpenAI API Documentation** pour DALL·E
- **Prompt Engineering Guide** pour l'optimisation
- **Color Psychology** pour les applications émotionnelles
- **Streamlit Documentation** pour les interfaces

---

*« L'IA transforme les mots en couleurs, les couleurs en mondes visuels. »* - Philosophie de la génération
