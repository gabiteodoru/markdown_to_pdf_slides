#!/usr/bin/env python3
"""
Split markdown file into individual slides based on --- separators.
Also converts each slide to clean HTML using markdown-it.
Usage: python3 markdown_to_pdf_slides.py input.md output_dir/
"""

import re
import os
import sys
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed


def measure_slide_height(html_file):
    """Measure the height of a slide in pixels using puppeteer."""
    try:
        # Use node with puppeteer to measure slide height
        script = f'''
const puppeteer = require('puppeteer');
(async () => {{
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  await page.setViewport({{width: 1024, height: 720}});
  await page.goto('file://{os.path.abspath(html_file)}');
  
  const measurements = await page.evaluate(() => {{
    const section = document.querySelector('section');
    return {{
      scrollHeight: section.scrollHeight,
      clientHeight: section.clientHeight
    }};
  }});
  
  console.log(JSON.stringify(measurements));
  await browser.close();
}})();
'''
        
        result = subprocess.run(['node', '-e', script], 
                              capture_output=True, text=True, check=True)
        
        measurements = eval(result.stdout.strip())  # Parse JSON-like output
        return measurements['scrollHeight'], measurements['clientHeight']
        
    except (subprocess.CalledProcessError, Exception) as e:
        print(f"Error measuring {html_file}: {e}")
        return None, None


def convert_html_to_pdf(html_file):
    """Convert HTML file to PDF using WeasyPrint."""
    try:
        pdf_file = html_file.replace('.html', '.pdf')
        result = subprocess.run([
            'weasyprint',
            '--encoding', 'utf-8',
            html_file, 
            pdf_file
        ], capture_output=True, text=True, check=True)
        
        # Check number of pages in the PDF
        try:
            pdfinfo_result = subprocess.run(['pdfinfo', pdf_file], 
                                          capture_output=True, text=True, check=True)
            pages_line = [line for line in pdfinfo_result.stdout.split('\n') if line.startswith('Pages:')]
            page_count = int(pages_line[0].split(':')[1].strip()) if pages_line else 1
        except:
            page_count = 1
        
        return pdf_file, page_count
        
    except subprocess.CalledProcessError as e:
        print(f"Error converting {html_file} to PDF: {e}")
        return None, 0


def create_html_from_markdown(md_file, font_scale=1.0):
    """Convert markdown file to clean HTML, measure height, and create PDF."""
    try:
        # Use markdown-it to convert to HTML
        result = subprocess.run(['markdown-it', md_file], 
                              capture_output=True, text=True, check=True)
        html_content = result.stdout
        
        # Calculate scaled font sizes
        base_font = int(24 * font_scale)
        
        # Create clean HTML template
        clean_html = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        @page {{
            size: 1024px 720px;
            margin: 0;
        }}
        body {{ 
            font-family: Arial, sans-serif; 
            padding: 30px; 
            width: 1024px; 
            height: 720px; 
            margin: 0; 
            overflow: hidden; 
            box-sizing: border-box; 
            font-size: {base_font}px;
            line-height: 1.4;
        }}
        section {{ font-size: 1em; }}
        pre {{ background: #f5f5f5; padding: 15px; border-radius: 4px; font-size: 0.8em; }}
        code {{ background: #f0f0f0; padding: 3px 6px; border-radius: 2px; font-size: 0.9em; }}
        h1 {{ color: #333; font-size: 2.2em; margin-bottom: 0.5em; font-weight: bold; }}
        h2 {{ color: #555; font-size: 1.6em; margin-bottom: 0.4em; font-weight: bold; }}
        ul {{ margin: 15px 0; }}
        li {{ margin: 8px 0; }}
        p {{ margin: 12px 0; }}
    </style>
</head>
<body>
    <section>
        {html_content}
    </section>
</body>
</html>'''
        
        # Write HTML file
        html_file = md_file.replace('.md', '.html')
        with open(html_file, 'w') as f:
            f.write(clean_html)
        
        # Measure the slide height
        scroll_height, client_height = measure_slide_height(html_file)
        
        # If overflowing and this is the first attempt, try auto-resize
        if scroll_height and scroll_height > 720 and font_scale == 1.0:
            # Calculate scale factor to fit content
            scale_factor = 720 / scroll_height * 0.95  # 5% margin for safety
            print(f"  Auto-resizing {html_file}: {scroll_height}px -> scaling font by {scale_factor:.2f}")
            
            # Recursively call with scaled font
            return create_html_from_markdown(md_file, scale_factor)
        
        # Convert to PDF
        pdf_file, page_count = convert_html_to_pdf(html_file)
        
        # If PDF has multiple pages, reduce font by 5% and try again
        if page_count > 1:
            new_scale = font_scale * 0.95  # Reduce by 5%
            print(f"  PDF has {page_count} pages, reducing font: {font_scale:.3f} -> {new_scale:.3f}")
            
            # Recursively call with smaller font
            return create_html_from_markdown(md_file, new_scale)
        
        return html_file, pdf_file, len(clean_html), scroll_height, client_height, page_count
        
    except subprocess.CalledProcessError as e:
        print(f"Error converting {md_file}: {e}")
        return None, None, 0, None, None, 0


def markdown_to_pdf_slides(input_file, output_dir):
    """Split markdown file into individual slide files and convert to HTML."""
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Read the input markdown file
    with open(input_file, 'r') as f:
        content = f.read()
    
    # Split on --- but keep the sections
    sections = re.split(r'^---$', content, flags=re.MULTILINE)
    
    # Create markdown files first
    md_files = []
    slide_count = 0
    for i, section in enumerate(sections):
        section = section.strip()
        if section:  # Skip empty sections
            slide_count += 1
            md_file = os.path.join(output_dir, f'slide-{i:02d}.md')
            
            with open(md_file, 'w') as f:
                f.write(section)
            
            md_files.append(md_file)
            print(f"Created {md_file} ({len(section.splitlines())} lines)")
    
    # Convert to HTML in parallel with max 8 workers
    print(f"\nConverting {len(md_files)} slides to HTML...")
    with ThreadPoolExecutor(max_workers=8) as executor:
        # Submit all conversion tasks
        future_to_file = {executor.submit(create_html_from_markdown, md_file): md_file 
                         for md_file in md_files}
        
        # Collect results
        html_count = 0
        pdf_count = 0
        pdf_files = []
        multi_page_pdfs = []
        for future in as_completed(future_to_file):
            md_file = future_to_file[future]
            try:
                html_file, pdf_file, size, scroll_height, client_height, page_count = future.result()
                if html_file:
                    html_count += 1
                    fit_status = f" FITS: {scroll_height}px" if scroll_height and scroll_height <= 720 else ""
                    
                    pdf_status = ""
                    if pdf_file:
                        pdf_count += 1
                        pdf_files.append(pdf_file)
                        if page_count > 1:
                            pdf_status = f" -> PDF ({page_count} pages)"
                            multi_page_pdfs.append((pdf_file, page_count))
                        else:
                            pdf_status = f" -> PDF"
                    
                    print(f"Created {html_file} ({size} bytes){fit_status}{pdf_status}")
            except Exception as e:
                print(f"Error processing {md_file}: {e}")
        
        # Report multi-page PDFs
        if multi_page_pdfs:
            print(f"\nMulti-page PDFs detected ({len(multi_page_pdfs)}):")
            for pdf_file, page_count in multi_page_pdfs:
                print(f"  {pdf_file}: {page_count} pages")
        
        # Combine PDFs if we have any
        if pdf_files:
            pdf_files.sort()  # Ensure correct order
            # Use directory name for the combined PDF
            dir_name = os.path.basename(os.path.normpath(output_dir))
            combined_pdf = os.path.join(output_dir, f'{dir_name}.pdf')
            try:
                # Use pdfunite to combine PDFs
                result = subprocess.run(['pdfunite'] + pdf_files + [combined_pdf], 
                                      capture_output=True, text=True, check=True)
                print(f"\nCombined {len(pdf_files)} PDFs into {combined_pdf}")
            except subprocess.CalledProcessError as e:
                print(f"Error combining PDFs: {e}")
                print(f"You can manually combine PDFs with: pdfunite slide-*.pdf {dir_name}.pdf")
    
    print(f"\nTotal slides created: {slide_count} markdown, {html_count} HTML, {pdf_count} PDF")
    return slide_count


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 markdown_to_pdf_slides.py input.md output_dir/")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_dir = sys.argv[2]
    
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)
    
    try:
        markdown_to_pdf_slides(input_file, output_dir)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()