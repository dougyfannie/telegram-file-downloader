import os
import subprocess

def aplicar_ocr(file_path, destino_ocr, destino_txt, processar_ocr=True, processar_txt=True):
    try:
        base = os.path.splitext(os.path.basename(file_path))[0]
        pdf_ocr_path = os.path.join(destino_ocr, base + "_ocr.pdf")
        txt_path = os.path.join(destino_txt, base + ".txt")

        if processar_ocr:
            os.makedirs(destino_ocr, exist_ok=True)
            subprocess.run(["ocrmypdf", file_path, pdf_ocr_path], check=True)
            print(f"📑 OCR salvo em: {pdf_ocr_path}")

        if processar_txt:
            os.makedirs(destino_txt, exist_ok=True)
            subprocess.run(["pdftotext", pdf_ocr_path if processar_ocr else file_path, txt_path], check=True)
            print(f"📄 Texto extraído salvo em: {txt_path}")

    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao aplicar OCR/TXT: {e}")
        print("ℹ️  Dica: o PDF pode já conter texto. Tente usar '--force-ocr' se necessário.")
