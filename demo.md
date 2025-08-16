# Markdown Slide Splitter

A Python script that splits markdown files into individual slides and converts them to PDF format.

**Author:** Gabi Teodoru  
**Contact:** gabiteodoru@gmail.com  
**License:** MIT

---

# Features

- Split markdown files on `---` separators into individual slides
- Convert each slide to clean HTML using <code>markdown-it</code>
- Automatically resize content to fit slide dimensions (1024x720px)
- Generate PDF files for each slide using <code>weasyprint</code>
- Combine all slides into a single PDF with <code>pdfunite</code>

---

# Dependencies

## System Requirements
- **Node.js** and **npm**
- **Python 3.6+**
- **poppler-utils** (for PDF manipulation)

## Node.js Packages
- **markdown-it** (markdown to HTML conversion)
- **puppeteer** (headless browser for measurements)

## Python Packages  
- **weasyprint** (HTML to PDF conversion)

---

# Installation

## Quick Install (Linux/macOS)
```bash
./install.sh
```

## Manual Installation

### Ubuntu/Debian:
```bash
# System packages
sudo apt update
sudo apt install nodejs npm poppler-utils

# Node.js packages  
npm install -g markdown-it puppeteer

# Python package
pip install -r requirements.txt
```

---

# Usage

```bash
python3 markdown_to_pdf_slides.py input.md output_dir/
```

### Example:
```bash
python3 markdown_to_pdf_slides.py lecture.md slides/
```

This will:
1. Create individual <code>.md</code> files for each slide in <code>slides/</code>
2. Convert each to HTML and PDF
3. Generate a combined PDF named after the output directory (e.g. <code>slides/slides.pdf</code>)

---

# Input Format

Separate slides in your markdown file using `---`:

```markdown
# Slide 1 Title
Content for first slide

---

# Slide 2 Title  
Content for second slide

---

# Slide 3 Title
Content for third slide
```

---

# Platform Support

- **Linux**: Full support
- **macOS**: Full support  
- **Windows**: Requires WSL

## Troubleshooting

- Ensure all dependencies are installed and accessible in <code>PATH</code>
- For permission errors, run with appropriate privileges
- If puppeteer fails, try installing it globally: <code>npm install -g puppeteer</code>

---

# NODE_PATH Configuration

**If you get "Cannot find module 'puppeteer'" errors**: Add <code>NODE_PATH</code> to your shell configuration:

```bash
# Add to ~/.bashrc (Linux) or ~/.zshrc (macOS)
export NODE_PATH=$(npm config get prefix)/lib/node_modules:$NODE_PATH

# Then restart your terminal or run:
source ~/.bashrc
```