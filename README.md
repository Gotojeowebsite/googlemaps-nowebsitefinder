# Google Maps - No Website Finder

This tool searches for businesses on Google Maps and filters out those that do not have a website listed.

## Setup

1.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Install Playwright Browsers**:
    ```bash
    playwright install chromium
    ```

## Usage

Run the scraper:
```bash
python scraper.py
```

The script will:
- Randomly select a local business niche (e.g., roofers, electricians, landscapers) in Bellaire, Texas.
- Scroll slowly through the results.
- Click each business to check for a website link.
- Save the Name, Address, Phone Number, Rating, Reviews, and Photo presence of 10 businesses without a website to `results.csv`.
- Use random pauses (3-7 seconds) to mimic human behavior.