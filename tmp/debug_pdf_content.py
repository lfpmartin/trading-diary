import fitz
import re
import os

files = [
    r"c:\Users\Felipe\Documents\GitHub\trading-diary\docs\pdf templates\nec_nota-corretagem_2026-03-05_bmf_8656918_N324543.pdf",
    r"c:\Users\Felipe\Documents\GitHub\trading-diary\docs\pdf templates\nec_nota-corretagem_2026-03-05_equitiesoption_8656918_N29906415.pdf",
    r"c:\Users\Felipe\Documents\GitHub\trading-diary\docs\pdf templates\nec_nota-corretagem_2026-03-05_spot_8656918_N29906416.pdf"
]

for file_path in files:
    print(f"\n--- Analyzing: {os.path.basename(file_path)} ---")
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        continue
        
    doc = fitz.open(file_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text("text") + "\n"
    
    # Print the last 1000 characters to see the footer/summary
    footer_start = max(0, len(full_text) - 1500)
    print("FOOTER TEXT PREVIEW:")
    print(full_text[footer_start:])
    
    # Try the regex I implemented
    balance_match = re.search(r'(?:Total\s+Líquido|Líquido|LÍQUIDO|Valor\s+Líquido)\s*(?:R\$\s*)?([\d.,]+)\s*([CDcd])', full_text)
    if balance_match:
        print(f"FOUND WITH REGEX: {balance_match.group(1)} {balance_match.group(2)}")
    else:
        print("REGEX FAILED TO FIND BALANCE")
        
    # Search for any "Líquido" occurrences
    print("ALL 'Líquido' MATCHES:")
    for m in re.finditer(r'(Líquido|Net).*?([\d.,]+)', full_text, re.I):
        print(f" - {m.group(0)}")
