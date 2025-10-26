#!/usr/bin/env python3
"""
📘 Annexe 3 : Exemples de code Python pour l'analyse des couleurs

Ce fichier contient des exemples pratiques de code Python pour l'analyse,
la manipulation et la visualisation des couleurs. Ces scripts peuvent être
utilisés comme base pour développer vos propres applications colorimétriques.
"""

import numpy as np
import matplotlib.pyplot as plt
import cv2
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import colorsys
from PIL import Image
import json
from typing import List, Tuple, Dict, Any


class ColorAnalyzer:
    """
    Classe pour l'analyse colorimétrique complète
    """

    def __init__(self):
        self.color_names = self._load_color_names()

    def _load_color_names(self) -> Dict[str, List[str]]:
        """Charge une base de données de noms de couleurs"""
        return {
            'red': ['#FF0000', '#DC143C', '#B22222', '#FF6347'],
            'blue': ['#0000FF', '#4169E1', '#1E90FF', '#00BFFF'],
            'green': ['#00FF00', '#32CD32', '#228B22', '#90EE90'],
            'yellow': ['#FFFF00', '#FFD700', '#FFA500', '#F0E68C'],
            'purple': ['#800080', '#8A2BE2', '#9370DB', '#DDA0DD'],
            'orange': ['#FFA500', '#FF8C00', '#FF6347', '#FF4500'],
            'pink': ['#FFC0CB', '#FF69B4', '#FF1493', '#DC143C'],
            'brown': ['#A52A2A', '#8B4513', '#D2691E', '#CD853F'],
            'gray': ['#808080', '#A9A9A9', '#C0C0C0', '#D3D3D3'],
            'black': ['#000000', '#2F2F2F', '#696969'],
            'white': ['#FFFFFF', '#F8F8FF', '#F5F5F5']
        }

    def extract_palette_kmeans(self, image_path: str, n_colors: int = 5,
                              color_space: str = 'rgb') -> np.ndarray:
        """
        Extrait une palette avec l'algorithme K-Means

        Args:
            image_path: Chemin vers l'image
            n_colors: Nombre de couleurs à extraire
            color_space: Espace colorimétrique ('rgb', 'lab', 'hsv')

        Returns:
            Palette de couleurs RGB
        """
        # Chargement de l'image
        image = cv2.imread(image_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pixels = image.reshape(-1, 3)

        # Conversion d'espace si nécessaire
        if color_space == 'lab':
            pixels = self.rgb_to_lab_batch(pixels)
        elif color_space == 'hsv':
            pixels = self.rgb_to_hsv_batch(pixels)

        # Clustering K-Means
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        labels = kmeans.fit_predict(pixels)
        centers = kmeans.cluster_centers_

        # Conversion retour RGB
        if color_space == 'lab':
            centers = self.lab_to_rgb_batch(centers)
        elif color_space == 'hsv':
            centers = self.hsv_to_rgb_batch(centers)

        # Tri par luminance
        luminance_order = [self.calculate_luminance(rgb) for rgb in centers]
        sorted_indices = np.argsort(luminance_order)[::-1]
        sorted_centers = centers[sorted_indices]

        return sorted_centers.astype(int)

    def rgb_to_lab_batch(self, rgb_pixels: np.ndarray) -> np.ndarray:
        """Convertit un batch de pixels RGB vers LAB"""
        lab_pixels = []
        for pixel in rgb_pixels:
            lab = self.rgb_to_lab(pixel)
            lab_pixels.append(lab)
        return np.array(lab_pixels)

    def rgb_to_lab(self, rgb: np.ndarray) -> np.ndarray:
        """Convertit RGB vers LAB"""
        rgb = rgb / 255.0

        # Matrice XYZ
        matrix = np.array([
            [0.4124, 0.3576, 0.1805],
            [0.2126, 0.7152, 0.0722],
            [0.0193, 0.1192, 0.9505]
        ])

        # Correction gamma
        rgb = np.where(rgb <= 0.04045, rgb / 12.92,
                      ((rgb + 0.055) / 1.055) ** 2.4)

        # RGB → XYZ
        xyz = np.dot(rgb, matrix.T)

        # Référence D65
        xyz_ref = np.array([0.95047, 1.0, 1.08883])
        xyz = xyz / xyz_ref

        # XYZ → LAB
        def f(t):
            return np.where(t > 0.008856, t ** (1/3),
                           (7.787 * t) + (16/116))

        fx, fy, fz = f(xyz[0]), f(xyz[1]), f(xyz[2])

        L = 116 * fy - 16
        a = 500 * (fx - fy)
        b = 200 * (fy - fz)

        return np.array([L, a, b])

    def calculate_luminance(self, rgb: np.ndarray) -> float:
        """Calcule la luminance d'une couleur RGB"""
        return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]

    def find_optimal_clusters(self, image_path: str, max_clusters: int = 15) -> int:
        """
        Trouve le nombre optimal de clusters avec la méthode du coude
        """
        image = cv2.imread(image_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pixels = image.reshape(-1, 3)

        inertias = []
        silhouette_scores = []

        for k in range(2, max_clusters + 1):
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = kmeans.fit_predict(pixels)
            inertias.append(kmeans.inertia_)

            if k > 2:
                silhouette = silhouette_score(pixels, labels)
                silhouette_scores.append(silhouette)

        # Recherche du coude
        differences = np.diff(inertias)
        second_differences = np.diff(differences)
        optimal_k = np.argmax(second_differences) + 2

        return optimal_k

    def create_palette_visualization(self, palette: np.ndarray,
                                   color_names: List[str] = None,
                                   save_path: str = None) -> None:
        """
        Crée une visualisation de palette
        """
        n_colors = len(palette)
        fig, axes = plt.subplots(1, n_colors, figsize=(2*n_colors, 2))

        if n_colors == 1:
            axes = [axes]

        for i, color in enumerate(palette):
            # Patch de couleur
            axes[i].imshow([[color/255.0]], extent=[0, 1, 0, 1])

            # Nom de couleur
            if color_names and i < len(color_names):
                axes[i].text(0.5, 0.5, color_names[i],
                           ha='center', va='center', fontsize=10,
                           bbox=dict(boxstyle='round,pad=0.3',
                                   facecolor='white', alpha=0.8))

            # Code hex
            hex_color = self.rgb_to_hex(color)
            axes[i].text(0.5, 0.1, hex_color,
                        ha='center', va='center', fontsize=8,
                        bbox=dict(boxstyle='round,pad=0.2',
                                facecolor='white', alpha=0.8))

            axes[i].set_xlim(0, 1)
            axes[i].set_ylim(0, 1)
            axes[i].axis('off')

        plt.suptitle(f'Palette de {n_colors} couleurs', fontsize=14)
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')

        plt.show()

        # Affichage des codes
        print("Codes hexadécimaux:")
        for i, color in enumerate(palette):
            hex_color = self.rgb_to_hex(color)
            name = color_names[i] if color_names and i < len(color_names) else "Inconnu"
            print(f"{i+1}. {hex_color} - {name}")

    def rgb_to_hex(self, rgb: np.ndarray) -> str:
        """Convertit RGB vers hexadécimal"""
        return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2]))

    def hex_to_rgb(self, hex_color: str) -> np.ndarray:
        """Convertit hexadécimal vers RGB"""
        hex_color = hex_color.lstrip('#')
        return np.array([int(hex_color[i:i+2], 16) for i in (0, 2, 4)])

    def classify_colors(self, rgb_colors: np.ndarray) -> List[Dict[str, Any]]:
        """Classifie les couleurs dans des catégories"""
        classifications = []

        for rgb in rgb_colors:
            hex_color = self.rgb_to_hex(rgb)
            closest_name = self.find_closest_color_name(rgb)
            category = self.categorize_color(rgb)

            classifications.append({
                'rgb': rgb.tolist(),
                'hex': hex_color,
                'name': closest_name,
                'category': category
            })

        return classifications

    def find_closest_color_name(self, rgb: np.ndarray) -> str:
        """Trouve le nom de couleur le plus proche"""
        min_distance = float('inf')
        closest_name = 'unknown'

        for category, hex_colors in self.color_names.items():
            for hex_color in hex_colors:
                color_rgb = self.hex_to_rgb(hex_color)
                distance = np.linalg.norm(rgb - color_rgb)

                if distance < min_distance:
                    min_distance = distance
                    closest_name = category

        return closest_name


def example_basic_palette_extraction():
    """
    Exemple 1: Extraction basique de palette
    """
    print("=== Exemple 1: Extraction de palette K-Means ===")

    analyzer = ColorAnalyzer()

    # Extraction de palette
    palette = analyzer.extract_palette_kmeans('images/sample_image.jpg', n_colors=5)

    # Classification
    classifications = analyzer.classify_colors(palette)

    # Visualisation
    color_names = [c['name'] for c in classifications]
    analyzer.create_palette_visualization(palette, color_names)

    # Sauvegarde
    with open('palette_results.json', 'w') as f:
        json.dump({
            'palette': palette.tolist(),
            'classifications': classifications,
            'method': 'kmeans_rgb'
        }, f, indent=2)


def example_advanced_analysis():
    """
    Exemple 2: Analyse avancée avec différents espaces colorimétriques
    """
    print("=== Exemple 2: Analyse avancée ===")

    analyzer = ColorAnalyzer()
    image_path = 'images/sample_image.jpg'

    # Comparaison des espaces colorimétriques
    spaces = ['rgb', 'lab', 'hsv']
    palettes = {}

    for space in spaces:
        palette = analyzer.extract_palette_kmeans(image_path, n_colors=5, color_space=space)
        palettes[space] = palette.tolist()

    # Visualisation comparative
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    for i, (space, palette) in enumerate(palettes.items()):
        palette_array = np.array(palette)
        for j, color in enumerate(palette_array):
            axes[i].imshow([[color/255.0]], extent=[j, j+1, 0, 1])
        axes[i].set_title(f'Espace {space.upper()}')
        axes[i].set_xlim(0, 5)
        axes[i].set_ylim(0, 1)
        axes[i].axis('off')

    plt.tight_layout()
    plt.savefig('comparison_spaces.png', dpi=300, bbox_inches='tight')
    plt.show()


def example_color_harmony_analysis():
    """
    Exemple 3: Analyse d'harmonie colorimétrique
    """
    print("=== Exemple 3: Analyse d'harmonie ===")

    def calculate_harmony_score(colors_hsv):
        """Calcule un score d'harmonie simple"""
        hues = [color[0] * 360 for color in colors_hsv]

        # Recherche de patterns harmoniques
        harmony_scores = {}

        # Complémentaire (180°)
        complementary_diffs = [min(abs(h1 - h2 - 180), 360 - abs(h1 - h2 - 180))
                              for h1 in hues for h2 in hues if h1 != h2]
        harmony_scores['complementary'] = 1 / (1 + np.mean(complementary_diffs))

        # Analogue (30°)
        analogous_diffs = [min(abs(h1 - h2 - 30), 360 - abs(h1 - h2 - 30))
                          for h1 in hues for h2 in hues if h1 != h2]
        harmony_scores['analogous'] = 1 / (1 + np.mean(analogous_diffs))

        # Triadique (120°)
        triadic_diffs = [min(abs(h1 - h2 - 120), 360 - abs(h1 - h2 - 120))
                        for h1 in hues for h2 in hues if h1 != h2]
        harmony_scores['triadic'] = 1 / (1 + np.mean(triadic_diffs))

        # Score composite
        composite_score = (harmony_scores['complementary'] * 0.3 +
                          harmony_scores['analogous'] * 0.4 +
                          harmony_scores['triadic'] * 0.3)

        return harmony_scores, composite_score

    # Test avec une palette
    test_palette = np.array([
        [255, 100, 100],  # Rouge
        [100, 255, 100],  # Vert
        [100, 100, 255],  # Bleu
        [255, 255, 100],  # Jaune
        [255, 100, 255]   # Magenta
    ])

    # Conversion HSV
    test_hsv = [colorsys.rgb_to_hsv(r/255, g/255, b/255) for r, g, b in test_palette]

    # Calcul d'harmonie
    harmony_scores, composite_score = calculate_harmony_score(test_hsv)

    print("Scores d'harmonie:")
    for harmony_type, score in harmony_scores.items():
        print(f"{harmony_type}: {score".3f"}")
    print(f"Score composite: {composite_score".3f"}")


def example_emotion_analysis():
    """
    Exemple 4: Analyse émotionnelle des couleurs
    """
    print("=== Exemple 4: Analyse émotionnelle ===")

    def analyze_emotional_impact(palette):
        """Analyse l'impact émotionnel d'une palette"""
        # Mapping couleur-émotion simplifié
        emotion_mapping = {
            'red': {'arousal': 0.9, 'valence': 0.1, 'intensity': 0.8},
            'blue': {'arousal': 0.3, 'valence': 0.7, 'intensity': 0.6},
            'yellow': {'arousal': 0.7, 'valence': 0.8, 'intensity': 0.7},
            'green': {'arousal': 0.4, 'valence': 0.6, 'intensity': 0.5},
            'purple': {'arousal': 0.5, 'valence': 0.5, 'intensity': 0.7}
        }

        analyzer = ColorAnalyzer()
        total_emotion = {'arousal': 0, 'valence': 0, 'intensity': 0}

        for color in palette:
            color_name = analyzer.find_closest_color_name(color)
            if color_name in emotion_mapping:
                for emotion_dim, value in emotion_mapping[color_name].items():
                    total_emotion[emotion_dim] += value

        # Normalisation
        n_colors = len(palette)
        for key in total_emotion:
            total_emotion[key] /= n_colors

        return total_emotion

    # Test avec palette
    test_palette = np.array([
        [255, 100, 100],  # Rouge
        [100, 100, 255],  # Bleu
        [255, 255, 100],  # Jaune
        [100, 255, 100],  # Vert
        [255, 100, 255]   # Magenta
    ])

    emotion_analysis = analyze_emotional_impact(test_palette)

    print("Analyse émotionnelle:")
    print(f"Arousal (activation): {emotion_analysis['arousal']".3f"}")
    print(f"Valence (plaisir): {emotion_analysis['valence']".3f"}")
    print(f"Intensity (intensité): {emotion_analysis['intensity']".3f"}")


def example_accessibility_check():
    """
    Exemple 5: Vérification d'accessibilité
    """
    print("=== Exemple 5: Vérification d'accessibilité ===")

    def check_color_contrast(color1, color2, text_size='normal'):
        """Vérifie le contraste selon WCAG"""
        def get_luminance(rgb):
            r, g, b = [x / 255.0 for x in rgb]
            r = r / 12.92 if r <= 0.03928 else ((r + 0.055) / 1.055) ** 2.4
            g = g / 12.92 if g <= 0.03928 else ((g + 0.055) / 1.055) ** 2.4
            b = b / 12.92 if b <= 0.03928 else ((b + 0.055) / 1.055) ** 2.4
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        lum1 = get_luminance(color1)
        lum2 = get_luminance(color2)

        contrast_ratio = (max(lum1, lum2) + 0.05) / (min(lum1, lum2) + 0.05)

        # Niveaux WCAG
        if text_size == 'large':
            aa_threshold = 3.0
            aaa_threshold = 4.5
        else:
            aa_threshold = 4.5
            aaa_threshold = 7.0

        compliance = {
            'contrast_ratio': contrast_ratio,
            'wcag_aa': contrast_ratio >= aa_threshold,
            'wcag_aaa': contrast_ratio >= aaa_threshold,
            'level': 'AAA' if contrast_ratio >= aaa_threshold else ('AA' if contrast_ratio >= aa_threshold else 'Fail')
        }

        return compliance

    # Test de contraste
    background = np.array([255, 255, 255])  # Blanc
    text_colors = [
        np.array([0, 0, 0]),      # Noir
        np.array([128, 128, 128]), # Gris
        np.array([255, 0, 0]),    # Rouge
        np.array([0, 0, 255])     # Bleu
    ]

    print("Vérification de contraste WCAG:")
    for color in text_colors:
        result = check_color_contrast(background, color)
        print(f"Couleur {color}: Ratio {result['contrast_ratio']".2f"}, Niveau {result['level']}")


def main():
    """
    Fonction principale pour exécuter tous les exemples
    """
    print("🎨 Exemples d'analyse colorimétrique")
    print("=" * 50)

    # Exécuter les exemples
    try:
        example_basic_palette_extraction()
        print()

        example_advanced_analysis()
        print()

        example_color_harmony_analysis()
        print()

        example_emotion_analysis()
        print()

        example_accessibility_check()
        print()

        print("✅ Tous les exemples ont été exécutés avec succès!")

    except Exception as e:
        print(f"❌ Erreur lors de l'exécution: {e}")
        print("Assurez-vous que les images de test sont présentes dans le dossier 'images/'")


if __name__ == "__main__":
    main()
