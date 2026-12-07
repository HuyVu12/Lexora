/** File types the server's reader accepts (`ingestion/files.py`). */
export const ACCEPT = '.txt,.html,.htm,.docx,.pdf';
/** Photos and scans the server's OCR reads (`ingestion/ocr.py`), on top of scanned PDFs. */
export const IMAGE_ACCEPT = '.png,.jpg,.jpeg,.tif,.tiff,.webp,.bmp';
export const isImage = (name: string) => IMAGE_ACCEPT.split(',').some((ext) => name.toLowerCase().endsWith(ext));

/** Base64 of a file's bytes for a JSON upload; chunked so large files do not overflow the argument list. */
export function toBase64(buffer: ArrayBuffer): string {
	const bytes = new Uint8Array(buffer);
	let binary = '';
	for (let i = 0; i < bytes.length; i += 0x8000) binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
	return btoa(binary);
}
