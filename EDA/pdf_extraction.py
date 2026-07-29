import os
import json
import fitz  # PyMuPDF
import re

# ✅ List of words to remove (stopwords)
STOPWORDS = {"A","a", "an","An","The","the", "of", "for","may be","be","far","and", "in", "or", "are", "is", "was", "Bill No. 121 of 2023", "Illustrations", "to", "by", "when", "what", "it", "who", "with", "that", "on", "this", "at", "as", "which", "be", "has", "such", "if", "any", "than", "he", "she", "him", "his", "her", "they", "them", "from", "but", "not", "so", "all", "their", "some", "each", "only", "those", "then", "there", "thus", "being", "may", "do", "shall", "will", "can", "must", "does", "did", "done", "having", "have", "had", "been", "also", "under", "over", "into", "onto", "about", "against", "between", "without", "after", "before", "because", "therefore", "hence", "more", "less", "while", "within", "outside", "among", "amongst", "where", "whereas", "whereby", "whether", "whom", "whose", "until", "unless", "wherein", "whereof", "whereupon", "wherever", "either", "description", "term", "extend", "months", "fine", "both", "Ditto", "Bailable", "Cognizable", "Non-cognizable", "Magistrate", "first", "class", "Any", "putting", "liable", "were", "provided", "otherwise", "extends", "done", "thereof", "(Shri Amit Shah, Minister of Home Affairs and Cooperation)", "Whoever", "MGIPMRND—277LS(S3)—10-08-2023.", "AS INTRODUCED IN LOK SABHA", "BILL", "to consolidate and amend the law relating to Criminal Procedure.", "LOK SABHA", "MGIPMRND—276LS—10-08-2023.", "MGIPMRND—278LS—10.08.2023.", "NEW DELHI;", "AMIT SHAH.", "The 9th August, 2023."}

def extract_text_from_pdf(pdf_path):
    """Extracts text from a PDF and returns a list of lines."""
    try:
        doc = fitz.open(pdf_path)
        extracted_lines = []
        for page in doc:
            lines = page.get_text("text").split("\n")
            extracted_lines.extend([line.strip() for line in lines if line.strip()])
        return extracted_lines
    except Exception as e:
        print(f"❌ Error extracting text from {pdf_path}: {e}")
        return None

def clean_text(text):
    """Removes stopwords, special characters, and keeps only letters and numbers."""
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text)  # ✅ Remove symbols, keep only letters and numbers
    words = text.split()
    cleaned_words = [word for word in words if word not in STOPWORDS]
    return " ".join(cleaned_words)

def parse_legal_text(lines):
    """Parses legal text into structured JSON format, ensuring chapters and sections retain full content."""
    legal_structure = {}
    current_law = None
    current_chapter = None
    chapter_content = []

    chapter_pattern = re.compile(r"CHAPTER\s+[IVXLCDM]+", re.IGNORECASE)  # Match "CHAPTER I, II, III..."
    
    for line in lines:
        cleaned_line = clean_text(line)  # ✅ Apply stopword removal & symbol cleanup
        
        # Identify Laws (Assuming Law names have specific keywords)
        if "BHARATIYA" in cleaned_line or "INDIAN PENAL CODE" in cleaned_line:  
            current_law = cleaned_line
            if current_law not in legal_structure:
                legal_structure[current_law] = {}
            continue
        
        # Identify Chapters
        chapter_match = chapter_pattern.match(cleaned_line)
        if chapter_match:
            if current_chapter and chapter_content:
                # ✅ Append instead of overwriting if chapter already exists
                if current_chapter in legal_structure[current_law]:
                    legal_structure[current_law][current_chapter] += " " + " ".join(chapter_content)
                else:
                    legal_structure[current_law][current_chapter] = " ".join(chapter_content)

            # ✅ Start a new chapter
            current_chapter = cleaned_line
            chapter_content = []  # Reset for new chapter
            continue  # Skip to next line

        # Append text to the current chapter (Avoiding overwriting)
        if current_law and current_chapter:
            chapter_content.append(cleaned_line)

    # ✅ Store last chapter's content properly
    if current_chapter and chapter_content:
        if current_chapter in legal_structure[current_law]:
            legal_structure[current_law][current_chapter] += " " + " ".join(chapter_content)
        else:
            legal_structure[current_law][current_chapter] = " ".join(chapter_content)

    return legal_structure

def process_all_pdfs(pdf_folder, output_json_path):
    """Extracts and processes all PDFs in the folder into a structured JSON file."""
    all_laws_data = {}

    for file_name in os.listdir(pdf_folder):
        if file_name.endswith(".pdf"):
            pdf_path = os.path.join(pdf_folder, file_name)
            print(f"📖 Processing: {file_name}...")

            extracted_lines = extract_text_from_pdf(pdf_path)
            if not extracted_lines:
                print(f"⚠️ Skipping {file_name} due to extraction error.")
                continue

            structured_data = parse_legal_text(extracted_lines)
            all_laws_data.update(structured_data)

    # Save structured data as JSON
    os.makedirs(os.path.dirname(output_json_path), exist_ok=True)
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(all_laws_data, f, indent=4, ensure_ascii=False)

    print(f"✅ Processed legal text saved at: {output_json_path}")

# Define folder containing PDFs and output JSON file path
pdf_folder = "LegalLawAI"
output_json_path = "pdf_to_text/Laws_structured.json"

# ✅ Run extraction and structuring
process_all_pdfs(pdf_folder, output_json_path)
