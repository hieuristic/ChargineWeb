#!/usr/bin/env python3
"""
Generate a reflectance/specular map from an RGB image.
Blue areas (low R, low G, high B) will be more reflective (brighter in the output).
"""

import sys
import numpy as np
from PIL import Image
import os

def generate_specular_map(input_path: str) -> str:
    """
    Generate a specular map where blue areas are more reflective.
    
    Args:
        input_path: Path to the input image
        
    Returns:
        Path to the output specular map
    """
    # Load image
    img = Image.open(input_path).convert('RGB')
    pixels = np.array(img, dtype=np.float32) / 255.0
    
    r = pixels[:, :, 0]
    g = pixels[:, :, 1]
    b = pixels[:, :, 2]
    
    # Calculate "blueness" - high when B is high and R, G are low
    # This detects water/ocean areas
    blueness = np.clip(b - np.maximum(r, g), 0, 1)
    
    # Also consider overall blue dominance
    blue_ratio = b / (r + g + b + 0.001)
    
    # Combine metrics for final reflectance
    # Water has high blueness and blue_ratio
    reflectance = blueness * 0.7 + (blue_ratio - 0.33) * 0.5
    reflectance = np.clip(reflectance, 0, 1)
    
    # Add a base reflectance for non-water areas (land has some specular too)
    base_reflectance = 0.05
    reflectance = base_reflectance + reflectance * (1.0 - base_reflectance)
    
    # Convert to 8-bit grayscale
    specular_map = (reflectance * 255).astype(np.uint8)
    
    # Create output image
    output_img = Image.fromarray(specular_map, mode='L')
    
    # Generate output path
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    output_dir = os.path.dirname(input_path)
    output_path = os.path.join(output_dir, f"{base_name}_specular.avif")
    
    # Save as AVIF
    output_img.save(output_path, format='AVIF', quality=90)
    
    print(f"Generated specular map: {output_path}")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_specular_map.py <input_image>")
        sys.exit(1)
    
    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)
    
    generate_specular_map(input_path)
