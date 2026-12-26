import os
import subprocess
import tempfile
from pathlib import Path
from PIL import Image
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "ضع_التوكن_هنا")

# الصيغ التي يحولها LibreOffice مباشرة
OFFICE_EXTS = {
    ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".odt", ".ods", ".odp", ".rtf", ".txt", ".csv", ".html", ".htm"
}

# صيغ الصور التي يحولها Pillow
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك! دزلي أي ملف (Word، Excel، PowerPoint، صور، TXT...) "
        "وراح أحوله إلك مباشرة إلى PDF بدون حدود."
    )


def convert_image_to_pdf(input_path: Path, output_path: Path):
    with Image.open(input_path) as img:
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(output_path, "PDF", resolution=100.0)


def convert_office_to_pdf(input_path: Path, out_dir: Path) -> Path:
    subprocess.run(
        [
            "libreoffice",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(out_dir),
            str(input_path),
        ],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    pdf_path = out_dir / f"{input_path.stem}.pdf"
    if not pdf_path.exists():
        raise FileNotFoundError("فشل إنشاء ملف PDF عبر LibreOffice")
    return pdf_path


async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg:
        return

    # جلب الملف أو الصورة
    if msg.document:
        tg_file = await msg.document.get_file()
        file_name = msg.document.file_name or "document"
    elif msg.photo:
        tg_file = await msg.photo[-1].get_file()
        file_name = "image.jpg"
    else:
        return

    ext = Path(file_name).suffix.lower()

    if ext == ".pdf":
        await msg.reply_text("هذا الملف هو أصلاً بصيغة PDF.")
        return

    status_msg = await msg.reply_text("⏳ جاري تحويل الملف إلى PDF...")

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            input_path = tmp_path / file_name
            output_path = tmp_path / f"{Path(file_name).stem}.pdf"

            await tg_file.download_to_drive(custom_path=str(input_path))

            if ext in IMAGE_EXTS:
                convert_image_to_pdf(input_path, output_path)
            elif ext in OFFICE_EXTS:
                output_path = convert_office_to_pdf(input_path, tmp_path)
            else:
                # محاولة أخيرة عبر LibreOffice للصيغ الأخرى
                output_path = convert_office_to_pdf(input_path, tmp_path)

            with open(output_path, "rb") as f:
                await msg.reply_document(
                    document=f,
                    filename=output_path.name,
                    caption="✅ تم التحويل إلى PDF بنجاح.",
                )

        await status_msg.delete()

    except Exception as e:
        await status_msg.edit_text(f"❌ صار خطأ أثناء التحويل:\n{e}")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO, handle_file))
    print("البوت يعمل الآن...")
    app.run_polling()


if __name__ == "__main__":
    main()
