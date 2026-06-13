# Brochure Generator

A Python FastAPI application for generating high-end, print-ready real estate brochures as PDFs. The system extracts property data from various sources, processes and ranks images, generates elegant descriptions, and renders multi-page brochures using Jinja2 templates and Playwright for PDF output.

---

## Example Output

<p align="center">
  <img src="examples/Screenshot%202026-06-13%20at%2015.48.32.png" alt="Example generated real estate brochure cover page" width="45%">
  <img src="examples/Screenshot%202026-06-13%20at%2015.48.38.png" alt="Example generated real estate brochure interior page" width="45%">
</p>

---

## Features

- **API Endpoints** for extracting property data, generating descriptions, and producing PDFs.
- **Image Quality Sorting** using OpenCV and scikit-image to select the best property images.
- **Amenities & Features Extraction** with icon mapping.
- **Automatic Location Mapping** with Google Maps static images and links.
- **Luxury Description Generation** using OpenAI GPT models.
- **Modular Jinja2 Templates** for flexible brochure layouts.
- **PDF Rendering** via Playwright for pixel-perfect output.
- **Debugging Support**: Saves generated HTML to `debug.html` for easy inspection.
- **Node.js Frontend**: A modern Node.js frontend is provided for user-friendly interaction with the API and brochure generation workflow.

---

## Requirements

- Python 3.9+
- [Poetry](https://python-poetry.org/) for dependency management
- [Node.js](https://nodejs.org/) (for Playwright and the frontend)
- [Playwright](https://playwright.dev/python/)

---

## Setup

1. **Clone the repository:**
    ```sh
    git clone <your-repo-url>
    cd brochure-gen
    ```

2. **Install Python dependencies with Poetry:**
    ```sh
    poetry install
    ```

3. **Install Playwright and its browsers:**
    ```sh
    poetry run playwright install
    ```

4. **Set up environment variables:**
    - Copy `.env.example` to `.env` and fill in your API keys (OpenAI, Google Fonts, Google Maps).

5. **Run the API server:**
    ```sh
    poetry run uvicorn src.main:app --reload
    ```

6. **Set up and run the Node.js frontend:**
    ```sh
    cd frontend
    npm install
    npm run dev
    ```
    The frontend will be available at [http://localhost:3000](http://localhost:3000) (or your configured port).

---

## Usage

- **Debug HTML:**  
  The HTML used for PDF generation is saved as `debug.html` in the project root for inspection.

- **Web Frontend:**  
  Use the Node.js frontend for an interactive, user-friendly interface to manage brochure creation and download PDFs.

---

## Project Structure

```
src/
  main.py                # FastAPI app and endpoints
  shared_models.py       # Pydantic models
  extractors/            # Data extractors for different sources
  render_pages/          # Jinja2 rendering utilities
  templates/             # Jinja2 HTML templates
  image_sorter.py        # Image quality scoring and sorting
  utils.py               # Shared utilities
frontend/
  ...                    # Node.js frontend source code
```

---

## Customization

- **Templates:**  
  Edit files in `src/templates/` to change brochure layout and style.

- **Image Scoring:**  
  Adjust weights in `src/image_sorter.py` to tune image selection.

- **Amenities Icons:**  
  Update the icon map in the Jinja2 templates for new amenities.

- **Frontend:**  
  Customize the Node.js frontend in the `frontend/` directory to fit your workflow or branding.

---

## License

MIT License

---

## Credits

- [FastAPI](https://fastapi.tiangolo.com/)
- [Playwright](https://playwright.dev/python/)
- [OpenAI](https://openai.com/)
- [OpenCV](https://opencv.org/)
- [scikit-image](https://scikit-image.org/)
- [Node.js](https://nodejs.org/)
