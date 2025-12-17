import face_recognition
import requests
from bs4 import BeautifulSoup
from PIL import Image
import io
import sys

def get_profile_picture_url(social_media_url):
    """
    Scrapes a social media page to find the main profile picture URL.
    This function is a basic example and will need to be adapted for specific sites.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
        }
        response = requests.get(social_media_url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        img_tag = soup.find('meta', property='og:image')
        if img_tag and img_tag.get('content'):
            return img_tag['content']
        else:
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error: Could not retrieve the webpage. {e}")
        return None

def compare_faces(known_image_path, profile_url):
    """
    Compares a known face with a face from a social media profile picture.
    """
    try:
        known_image = face_recognition.load_image_file(known_image_path)
        known_face_encodings = face_recognition.face_encodings(known_image)

        if not known_face_encodings:
            print("Error: No face found in the provided known image.")
            return

        known_face_encoding = known_face_encodings[0]

        profile_pic_url = get_profile_picture_url(profile_url)
        if not profile_pic_url:
            print("Error: Could not find a profile picture on the provided URL.")
            return

        print(f"Found profile picture URL: {profile_pic_url}")

        response = requests.get(profile_pic_url)
        response.raise_for_status()
        unknown_image = Image.open(io.BytesIO(response.content))
        unknown_image.save("profile_pic_downloaded.jpg")
        
        unknown_face_encodings = face_recognition.face_encodings(face_recognition.load_image_file("profile_pic_downloaded.jpg"))

        if not unknown_face_encodings:
            print("Result: No face found in the profile picture.")
            return

        results = face_recognition.compare_faces([known_face_encoding], unknown_face_encodings[0])

        if results[0]:
            print("Result: MATCH FOUND. The person in the image is likely the owner of this profile.")
        else:
            print("Result: NO MATCH. The person in the image does not match the profile picture.")

    except FileNotFoundError:
        print(f"Error: The file '{known_image_path}' was not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python src/profile_finder.py <path_to_known_image> <social_media_profile_url>")
        sys.exit(1)

    known_image_file = sys.argv[1]
    social_media_url = sys.argv[2]
    
    compare_faces(known_image_file, social_media_url)
