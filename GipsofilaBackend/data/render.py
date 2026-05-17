import pandas as pd
import json

def excel_to_test_json(file_path, output_name):
    # Excelni o'qiymiz (Header yo'q deb hisoblaymiz, chunki 1-qatordan savol boshlangan)
    df = pd.read_excel(file_path, header=None)
    
    testlar = []
    current_test = {}
    
    for index, row in df.iterrows():
        val_0 = str(row[0]).strip() # Savol raqami yoki A, B, C, D
        val_1 = str(row[1]).strip() # Savol matni yoki Variant matni
        
        # Agar val_0 raqam bo'lsa (1, 2, 3...) - Bu yangi savol boshlanishi
        if val_0.isdigit():
            if current_test:
                testlar.append(current_test)
            
            current_test = {
                "savol": val_1
            }
        
        # Agar val_0 harf bo'lsa (A, B, C, D) - Bu variantlar
        elif val_0 in ['A', 'B', 'C', 'D']:
            clean_text = val_1
            # To'g'ri javobni aniqlash (# belgisini tekshiramiz)
            if val_1.startswith('#'):
                clean_text = val_1.replace('#', '').strip()
            
            current_test[val_0] = clean_text

    # Oxirgi savolni qo'shish
    if current_test:
        testlar.append(current_test)

    # JSON faylga saqlash
    with open(output_name, 'w', encoding='utf-8') as f:
        json.dump(testlar, f, indent=4, ensure_ascii=False)
    
    print(f"Muvaffaqiyatli yakunlandi! {len(testlar)} ta savol JSON-ga o'tkazildi.")

# Ishga tushirish
excel_to_test_json("pedagogika.xlsx", "pedagogika_data.json")