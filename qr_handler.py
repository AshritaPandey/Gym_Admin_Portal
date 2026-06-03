# QR Handler Module
# Generates beautiful member check-in badges and scans/decodes QR codes from webcam feeds or upload files.

import qrcode
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
import io
import json
import os

class QRHandler:
    @staticmethod
    def generate_member_badge(member_id, member_name):
        """Generates a highly styled, printable member badge with QR code and gym branding."""
        # 1. Create a raw black & white QR code containing JSON metadata
        qr_data = json.dumps({"member_id": member_id, "name": member_name})
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H, # High error correction for scanning
            box_size=8,
            border=2,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # Style the QR code (Royal Purple foreground, White background)
        qr_img = qr.make_image(fill_color="#7844FF", back_color="white").convert("RGB")
        
        # 2. Build a beautiful background badge canvas (Width: 380px, Height: 500px)
        badge = Image.new("RGB", (380, 500), "#131224") # Deep navy-purple background
        draw = ImageDraw.Draw(badge)
        
        # Draw elegant borders and accent bars
        draw.rectangle([(10, 10), (370, 490)], outline="#7844FF", width=3) # Neon purple inner border
        draw.rectangle([(20, 20), (360, 80)], fill="#23203C") # Top banner background (Deep slate purple)
        
        # Top banner text (Gym Branding)
        try:
            # Try to load a nice font, fall back to default if unavailable
            font_title = ImageFont.load_default()
            font_subtitle = ImageFont.load_default()
            font_name = ImageFont.load_default()
        except IOError:
            font_title = ImageFont.load_default()
            font_subtitle = ImageFont.load_default()
            font_name = ImageFont.load_default()
            
        # Draw Gym Brand Title
        draw.text((190, 35), "PURPLE BULL GYM", fill="#FFFFFF", anchor="mm")
        draw.text((190, 65), "MEMBER PASS", fill="#7844FF", anchor="mm")
        
        # Paste the QR code onto the canvas center (x=60, y=120, qr size=260x260)
        qr_resized = qr_img.resize((260, 260))
        badge.paste(qr_resized, (60, 110))
        
        # Draw Member info section (Bottom Banner)
        draw.rectangle([(20, 390), (360, 480)], fill="#23203C") # Contrast dark slate purple banner
        
        # Draw Member Details
        draw.text((190, 415), "MEMBER NAME", fill="#9F9EB8", anchor="mm")
        # Truncate long names to fit on the card
        display_name = member_name if len(member_name) <= 22 else member_name[:19] + "..."
        draw.text((190, 440), display_name.upper(), fill="#7844FF", anchor="mm")
        draw.text((190, 465), f"ID: PB-{member_id:04d}", fill="#FFFFFF", anchor="mm")
        
        # Convert to bytes for easy streamlit download/display
        img_byte_arr = io.BytesIO()
        badge.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        return img_byte_arr.getvalue()

    @staticmethod
    def decode_qr_image(image_bytes):
        """Decodes a QR code from image bytes. Returns (success_bool, member_id_int, error_message)."""
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return False, None, "Could not decode uploaded image file."
                
            # Initialize OpenCV's built-in QR Code detector (lightweight and dependency-free)
            detector = cv2.QRCodeDetector()
            data, bbox, _ = detector.detectAndDecode(img)
            
            if not data:
                return False, None, "No QR Code detected in the image. Please ensure the QR is clear and well-lit."
                
            # Parse metadata
            try:
                payload = json.loads(data)
                member_id = int(payload.get("member_id"))
                return True, member_id, None
            except (json.JSONDecodeError, ValueError, TypeError):
                # Fallback in case raw text was encoded
                if data.isdigit():
                    return True, int(data), None
                elif "member_id" in data:
                    # Try manual parse if format got mangled
                    import re
                    match = re.search(r'"member_id":\s*(\d+)', data)
                    if match:
                        return True, int(match.group(1)), None
                return False, None, "Invalid QR code payload format. This badge may not belong to FitLife Club."
                
        except Exception as e:
            return False, None, f"Error scanning QR: {str(e)}"
            
    @staticmethod
    def decode_frame(frame):
        """Decodes QR code from an OpenCV webcam frame (numpy array). Returns (member_id_int, bounding_box_points)."""
        detector = cv2.QRCodeDetector()
        data, bbox, _ = detector.detectAndDecode(frame)
        if data:
            try:
                payload = json.loads(data)
                return int(payload.get("member_id")), bbox
            except (json.JSONDecodeError, ValueError, TypeError):
                if data.isdigit():
                    return int(data), bbox
        return None, bbox
