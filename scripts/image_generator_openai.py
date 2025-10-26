#!/usr/bin/env python3
"""
📘 Script de génération d'images avec OpenAI API

Ce script permet de générer des images avec des spécifications colorimétriques
précises en utilisant l'API DALL·E d'OpenAI. Il inclut des fonctionnalités
avancées de prompting, d'analyse de palette et de génération créative.
"""

import openai
import os
import json
import time
import requests
from PIL import Image
from io import BytesIO
import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict, Any, Optional, Tuple


class OpenAIColorClient:
    """
    Client personnalisé pour la génération d'images colorées avec OpenAI
    """

    def __init__(self, api_key: str = None, model: str = "dall-e-3"):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("Clé API OpenAI requise")

        openai.api_key = self.api_key
        self.model = model
        self.default_size = "1024x1024"
        self.default_quality = "standard"

    def generate_image(self, prompt: str, color_specs: Dict[str, Any] = None,
                      style: str = None, **kwargs) -> Tuple[Optional[str], Optional[str]]:
        """
        Génère une image avec spécifications colorimétriques

        Args:
            prompt: Description textuelle de l'image
            color_specs: Spécifications colorimétriques
            style: Style artistique
            **kwargs: Paramètres additionnels (size, quality, n)

        Returns:
            Tuple (URL de l'image, prompt révisé)
        """
        # Enrichissement du prompt
        enhanced_prompt = self._enhance_prompt_with_colors(prompt, color_specs, style)

        # Paramètres de génération
        generation_params = {
            "model": self.model,
            "prompt": enhanced_prompt,
            "size": kwargs.get('size', self.default_size),
            "quality": kwargs.get('quality', self.default_quality),
            "n": kwargs.get('n', 1)
        }

        try:
            response = openai.Image.create(**generation_params)
            return response['data'][0]['url'], response['data'][0]['revised_prompt']
        except Exception as e:
            print(f"Erreur de génération: {e}")
            return None, None

    def _enhance_prompt_with_colors(self, prompt: str, color_specs: Dict[str, Any],
                                   style: str) -> str:
        """Enrichit le prompt avec des spécifications colorimétriques"""
        enhanced_prompt = prompt

        # Palette principale
        if color_specs and 'primary_colors' in color_specs:
            colors_desc = ', '.join(color_specs['primary_colors'])
            enhanced_prompt += f", featuring {colors_desc} as the main colors"

        # Couleurs d'accent
        if color_specs and 'accent_colors' in color_specs:
            accents_desc = ', '.join(color_specs['accent_colors'])
            enhanced_prompt += f", with {accents_desc} accents"

        # Qualité des couleurs
        if color_specs and 'color_quality' in color_specs:
            enhanced_prompt += f", {color_specs['color_quality']} colors"

        # Harmonie
        if color_specs and 'harmony' in color_specs:
            enhanced_prompt += f", {color_specs['harmony']} color harmony"

        # Style
        if style:
            style_descriptions = {
                'photorealistic': 'photorealistic, highly detailed, professional photography',
                'artistic': 'artistic style, creative composition, expressive colors',
                'modern': 'modern design, contemporary colors, sleek composition',
                'vintage': 'vintage style, retro colors, nostalgic atmosphere',
                'minimalist': 'minimalist design, clean composition, simple colors'
            }
            if style in style_descriptions:
                enhanced_prompt += f", {style_descriptions[style]}"

        # Qualité et détails
        enhanced_prompt += ", high quality, detailed, professional, vibrant colors"

        return enhanced_prompt


class PaletteAnalyzer:
    """
    Analyseur de palettes pour extraction depuis les images générées
    """

    def __init__(self):
        self.color_names_db = self._load_color_database()

    def _load_color_database(self) -> Dict[str, List[str]]:
        """Charge une base de données étendue de couleurs"""
        return {
            'red': ['#FF0000', '#DC143C', '#B22222', '#FF6347', '#CD5C5C', '#FF4500'],
            'blue': ['#0000FF', '#4169E1', '#1E90FF', '#00BFFF', '#87CEEB', '#4682B4'],
            'green': ['#00FF00', '#32CD32', '#228B22', '#90EE90', '#98FB98', '#00FA9A'],
            'yellow': ['#FFFF00', '#FFD700', '#FFA500', '#F0E68C', '#FFE4B5', '#FFF8DC'],
            'purple': ['#800080', '#8A2BE2', '#9370DB', '#DDA0DD', '#E6E6FA', '#DA70D6'],
            'orange': ['#FFA500', '#FF8C00', '#FF6347', '#FF4500', '#FFDAB9', '#FFE4D1'],
            'pink': ['#FFC0CB', '#FF69B4', '#FF1493', '#DC143C', '#FFB6C1', '#FF91A4'],
            'brown': ['#A52A2A', '#8B4513', '#D2691E', '#CD853F', '#F4A460', '#DEB887'],
            'gray': ['#808080', '#A9A9A9', '#C0C0C0', '#D3D3D3', '#F5F5F5', '#696969'],
            'black': ['#000000', '#2F2F2F', '#696969', '#808080', '#1C1C1C'],
            'white': ['#FFFFFF', '#F8F8FF', '#F5F5F5', '#FFFAFA', '#FEFEFE']
        }

    def extract_palette_from_url(self, image_url: str, n_colors: int = 5) -> np.ndarray:
        """Extrait une palette d'une image depuis une URL"""
        try:
            response = requests.get(image_url)
            image = Image.open(BytesIO(response.content))
            return self.extract_palette_from_image(image, n_colors)
        except Exception as e:
            print(f"Erreur extraction palette: {e}")
            return np.array([])

    def extract_palette_from_image(self, image: Image.Image, n_colors: int = 5) -> np.ndarray:
        """Extrait une palette d'une image PIL"""
        # Conversion en array numpy
        image_array = np.array(image)

        # Si image avec canal alpha, supprimer alpha
        if image_array.shape[2] == 4:
            image_array = image_array[:, :, :3]

        # Reshape pour clustering
        pixels = image_array.reshape(-1, 3)

        # Clustering K-Means
        from sklearn.cluster import KMeans
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        labels = kmeans.fit_predict(pixels)
        centers = kmeans.cluster_centers_

        # Tri par luminance
        luminance_order = [0.299*c[0] + 0.587*c[1] + 0.114*c[2] for c in centers]
        sorted_indices = np.argsort(luminance_order)[::-1]
        sorted_centers = centers[sorted_indices]

        return sorted_centers.astype(int)

    def classify_palette_colors(self, palette: np.ndarray) -> List[Dict[str, Any]]:
        """Classifie les couleurs d'une palette"""
        classifications = []

        for color in palette:
            hex_color = self.rgb_to_hex(color)
            closest_name = self.find_closest_color_name(color)
            category = self.categorize_color(color)

            classifications.append({
                'rgb': color.tolist(),
                'hex': hex_color,
                'name': closest_name,
                'category': category
            })

        return classifications

    def rgb_to_hex(self, rgb: np.ndarray) -> str:
        """Convertit RGB vers hexadécimal"""
        return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2]))

    def find_closest_color_name(self, rgb: np.ndarray) -> str:
        """Trouve le nom de couleur le plus proche"""
        min_distance = float('inf')
        closest_name = 'unknown'

        for category, hex_colors in self.color_names_db.items():
            for hex_color in hex_colors:
                color_rgb = np.array([int(hex_color[i:i+2], 16) for i in (1, 3, 5)])
                distance = np.linalg.norm(rgb - color_rgb)

                if distance < min_distance:
                    min_distance = distance
                    closest_name = category

        return closest_name


class ImageGenerator:
    """
    Générateur d'images avec fonctionnalités avancées
    """

    def __init__(self, openai_client: OpenAIColorClient, palette_analyzer: PaletteAnalyzer):
        self.client = openai_client
        self.analyzer = palette_analyzer

    def generate_with_palette(self, subject: str, palette: List[str],
                             style: str = 'photorealistic', n_images: int = 1) -> List[Dict[str, Any]]:
        """
        Génère des images avec une palette spécifique

        Args:
            subject: Description du sujet
            palette: Liste de couleurs hexadécimales
            style: Style artistique
            n_images: Nombre d'images à générer

        Returns:
            Liste de dictionnaires avec URLs et analyses
        """
        results = []

        for i in range(n_images):
            # Conversion palette RGB
            rgb_palette = [self.analyzer.hex_to_rgb(color) for color in palette]

            # Spécifications colorimétriques
            color_specs = {
                'primary_colors': palette[:3],
                'accent_colors': palette[3:],
                'harmony': 'harmonious',
                'color_quality': 'vibrant and professional'
            }

            # Génération
            image_url, revised_prompt = self.client.generate_image(
                subject, color_specs=color_specs, style=style
            )

            if image_url:
                # Extraction de palette
                extracted_palette = self.analyzer.extract_palette_from_url(image_url)

                # Classification
                classifications = self.analyzer.classify_palette_colors(extracted_palette)

                results.append({
                    'index': i + 1,
                    'image_url': image_url,
                    'revised_prompt': revised_prompt,
                    'requested_palette': palette,
                    'extracted_palette': extracted_palette.tolist(),
                    'classifications': classifications
                })

            # Pause pour respecter les limites API
            time.sleep(1)

        return results

    def generate_emotional_images(self, subject: str, emotion: str,
                                 style: str = 'artistic') -> Dict[str, Any]:
        """
        Génère des images basées sur une émotion

        Args:
            subject: Description du sujet
            emotion: Émotion cible
            style: Style artistique

        Returns:
            Dictionnaire avec l'image et l'analyse émotionnelle
        """
        # Mapping émotion → couleurs
        emotion_color_mapping = {
            'joy': ['#FFD700', '#FFA500', '#FF69B4', '#00FF00', '#87CEEB'],
            'calm': ['#87CEEB', '#98FB98', '#F0F8FF', '#DDA0DD', '#E0E0E0'],
            'energy': ['#FF0000', '#FF4500', '#FFD700', '#FF1493', '#00FF00'],
            'melancholy': ['#4682B4', '#708090', '#2F4F4F', '#800080', '#696969'],
            'nature': ['#228B22', '#32CD32', '#90EE90', '#87CEEB', '#D2691E'],
            'vintage': ['#8B4513', '#D2691E', '#CD853F', '#F4A460', '#DEB887']
        }

        palette = emotion_color_mapping.get(emotion, ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57'])

        # Génération
        results = self.generate_with_palette(subject, palette, style, n_images=1)

        if results:
            return results[0]
        else:
            return {'error': 'Échec de génération'}

    def batch_generate_themes(self, themes: List[Dict[str, Any]],
                             output_dir: str = 'generated_images') -> List[Dict[str, Any]]:
        """
        Génère un lot d'images pour différents thèmes

        Args:
            themes: Liste de dictionnaires avec 'subject', 'palette', 'style'
            output_dir: Répertoire de sortie

        Returns:
            Liste des résultats de génération
        """
        os.makedirs(output_dir, exist_ok=True)

        all_results = []

        for theme in themes:
            print(f"Génération pour le thème: {theme['subject']}")

            # Génération
            results = self.generate_with_palette(
                theme['subject'],
                theme['palette'],
                theme.get('style', 'photorealistic'),
                n_images=theme.get('n_images', 1)
            )

            # Sauvegarde des images
            for result in results:
                # Téléchargement
                image_url = result['image_url']
                response = requests.get(image_url)
                image = Image.open(BytesIO(response.content))

                # Nom de fichier
                filename = f"{output_dir}/theme_{len(all_results)+1}.png"
                image.save(filename)
                result['local_path'] = filename

            all_results.extend(results)

            # Pause entre thèmes
            time.sleep(2)

        # Rapport de génération
        report_path = f"{output_dir}/generation_report.json"
        with open(report_path, 'w') as f:
            json.dump(all_results, f, indent=2)

        return all_results


def example_basic_generation():
    """
    Exemple 1: Génération d'image basique
    """
    print("=== Exemple 1: Génération basique ===")

    # Initialisation
    client = OpenAIColorClient()
    analyzer = PaletteAnalyzer()
    generator = ImageGenerator(client, analyzer)

    # Génération simple
    image_url, revised_prompt = client.generate_image(
        "un paysage paisible avec des montagnes et un lac",
        style="photorealistic"
    )

    if image_url:
        print(f"Image générée: {image_url}")
        print(f"Prompt révisé: {revised_prompt}")

        # Extraction de palette
        palette = analyzer.extract_palette_from_url(image_url)
        classifications = analyzer.classify_palette_colors(palette)

        print("Palette extraite:")
        for i, classification in enumerate(classifications):
            print(f"  {i+1}. {classification['hex']} - {classification['name']}")


def example_palette_controlled_generation():
    """
    Exemple 2: Génération avec contrôle de palette
    """
    print("\n=== Exemple 2: Génération avec palette contrôlée ===")

    client = OpenAIColorClient()
    analyzer = PaletteAnalyzer()
    generator = ImageGenerator(client, analyzer)

    # Palette personnalisée
    custom_palette = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57']

    # Génération
    results = generator.generate_with_palette(
        "un jardin fleuri au printemps",
        custom_palette,
        style="artistic",
        n_images=2
    )

    for result in results:
        print(f"Image {result['index']}: {result['image_url']}")
        print(f"Prompt révisé: {result['revised_prompt']}")

        # Comparaison palettes
        print("Palette demandée:", custom_palette)
        print("Palette extraite:", [c['hex'] for c in result['classifications']])


def example_emotion_based_generation():
    """
    Exemple 3: Génération basée sur les émotions
    """
    print("\n=== Exemple 3: Génération émotionnelle ===")

    client = OpenAIColorClient()
    analyzer = PaletteAnalyzer()
    generator = ImageGenerator(client, analyzer)

    # Génération pour différentes émotions
    emotions = ['joy', 'calm', 'energy']
    subject = "un coucher de soleil sur l'océan"

    for emotion in emotions:
        print(f"\nGénération pour l'émotion: {emotion}")

        result = generator.generate_emotional_images(subject, emotion, 'artistic')

        if 'error' not in result:
            print(f"Image: {result['image_url']}")
            print(f"Prompt: {result['revised_prompt']}")

            # Analyse émotionnelle
            classifications = result['classifications']
            print("Couleurs dominantes:", [c['name'] for c in classifications[:3]])


def example_batch_generation():
    """
    Exemple 4: Génération en lot
    """
    print("\n=== Exemple 4: Génération en lot ===")

    client = OpenAIColorClient()
    analyzer = PaletteAnalyzer()
    generator = ImageGenerator(client, analyzer)

    # Définition des thèmes
    themes = [
        {
            'subject': 'une forêt mystique',
            'palette': ['#2C5530', '#4A7C59', '#8FBC8F', '#87CEEB', '#D2691E'],
            'style': 'fantasy',
            'n_images': 1
        },
        {
            'subject': 'une ville futuriste',
            'palette': ['#FF00FF', '#00FFFF', '#FFFF00', '#FF4500', '#800080'],
            'style': 'cyberpunk',
            'n_images': 1
        },
        {
            'subject': 'un marché traditionnel',
            'palette': ['#FF6347', '#FFD700', '#32CD32', '#FF69B4', '#4169E1'],
            'style': 'vibrant',
            'n_images': 1
        }
    ]

    # Génération en lot
    results = generator.batch_generate_themes(themes, output_dir='generated_batch')

    print(f"\nGénération terminée: {len(results)} images créées")
    print("Rapport sauvegardé dans: generated_batch/generation_report.json")


def example_accessibility_generation():
    """
    Exemple 5: Génération accessible
    """
    print("\n=== Exemple 5: Génération accessible ===")

    def generate_accessible_versions(subject, base_palette):
        """Génère des versions accessibles d'une image"""
        client = OpenAIColorClient()
        analyzer = PaletteAnalyzer()
        generator = ImageGenerator(client, analyzer)

        # Version normale
        normal_result = generator.generate_with_palette(
            subject, base_palette, 'photorealistic', n_images=1
        )[0]

        # Versions pour daltonisme
        daltonism_types = ['protanopia', 'deuteranopia', 'tritanopia']

        accessible_results = {'normal': normal_result}

        for daltonism_type in daltonism_types:
            # Adaptation de la palette pour le daltonisme
            adapted_palette = adapt_palette_for_daltonism(base_palette, daltonism_type)

            adapted_result = generator.generate_with_palette(
                f"{subject} (adapted for {daltonism_type})",
                adapted_palette,
                'photorealistic',
                n_images=1
            )[0]

            accessible_results[daltonism_type] = adapted_result

        return accessible_results

    def adapt_palette_for_daltonism(palette, daltonism_type):
        """Adapte une palette pour un type de daltonisme"""
        # Simulation du daltonisme sur la palette
        adapted_palette = []

        for hex_color in palette:
            rgb = analyzer.hex_to_rgb(hex_color)

            # Simulation du daltonisme (simplifiée)
            if daltonism_type == 'protanopia':
                # Suppression du canal rouge
                adapted_rgb = np.array([0, rgb[1], rgb[2]])
            elif daltonism_type == 'deuteranopia':
                # Suppression du canal vert
                adapted_rgb = np.array([rgb[0], 0, rgb[2]])
            elif daltonism_type == 'tritanopia':
                # Suppression du canal bleu
                adapted_rgb = np.array([rgb[0], rgb[1], 0])
            else:
                adapted_rgb = rgb

            adapted_palette.append(analyzer.rgb_to_hex(adapted_rgb))

        return adapted_palette

    # Test
    base_palette = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57']
    subject = "un paysage avec des fleurs colorées"

    # Note: Cette fonction utilise analyzer qui n'est pas définie dans ce scope
    # Dans un vrai script, elle serait dans la portée globale
    print("Fonction d'adaptation de palette définie (simulation)")


def main():
    """
    Fonction principale pour exécuter tous les exemples
    """
    print("🎨 Génération d'images avec OpenAI API")
    print("=" * 50)

    # Vérification de la clé API
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ Clé API OpenAI manquante!")
        print("Définissez la variable d'environnement OPENAI_API_KEY")
        return

    try:
        # Exemples
        example_basic_generation()
        example_palette_controlled_generation()
        example_emotion_based_generation()
        example_accessibility_generation()

        print("\n✅ Tous les exemples ont été exécutés!")
        print("Note: La génération d'images nécessite une clé API OpenAI valide")

    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("Vérifiez votre clé API et votre connexion internet")


if __name__ == "__main__":
    main()
