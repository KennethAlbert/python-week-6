import requests
import os
import hashlib
from urllib.parse import urlparse

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URLs from user
    urls_input = input("Please enter image URLs (separated by commas): ")
    urls = [url.strip() for url in urls_input.split(',') if url.strip()]
    
    if not urls:
        print("No URLs provided. Exiting.")
        return
    
    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)
    
    # Track downloaded images to prevent duplicates
    downloaded_hashes = set()
    successful_downloads = 0
    
    for url in urls:
        try:
            print(f"\nProcessing: {url}")
            
            # Validate URL format
            if not url.startswith(('http://', 'https://')):
                print(f"✗ Invalid URL: {url}")
                continue
                
            # Fetch the image with timeout
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Check if content is an image
            content_type = response.headers.get('content-type', '')
            if not content_type.startswith('image/'):
                print(f"✗ Not an image: {content_type}")
                continue
                
            # Check file size (limit to 10MB)
            if len(response.content) > 10 * 1024 * 1024:
                print("✗ File too large (max 10MB)")
                continue
                
            # Check for duplicates
            file_hash = hashlib.md5(response.content).hexdigest()
            if file_hash in downloaded_hashes:
                print("✗ Duplicate image, skipping")
                continue
                
            # Generate filename
            filename = os.path.basename(urlparse(url).path)
            if not filename or '.' not in filename:
                ext = content_type.split('/')[-1]
                filename = f"image_{file_hash[:8]}.{ext}"
                
            filepath = os.path.join("Fetched_Images", filename)
            
            # Save the image
            with open(filepath, 'wb') as f:
                f.write(response.content)
                
            downloaded_hashes.add(file_hash)
            print(f"✓ Successfully fetched: {filename}")
            successful_downloads += 1
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e}")
        except Exception as e:
            print(f"✗ Error: {e}")
    
    print(f"\nDownloaded {successful_downloads} of {len(urls)} images")
    if successful_downloads > 0:
        print("Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()