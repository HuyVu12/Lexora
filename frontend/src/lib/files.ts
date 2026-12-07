/** File types the server's reader accepts (`ingestion/files.py`). */
export const ACCEPT = '.txt,.html,.htm,.docx,.pdf';

/** Base64 of a file's bytes for a JSON upload; chunked so large files do not overflow the argument list. */
export function toBase64(buffer: ArrayBuffer): string {
	const bytes = new Uint8Array(buffer);
	let binary = '';
	for (let i = 0; i < bytes.length; i += 0x8000) binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
	return btoa(binary);
}
