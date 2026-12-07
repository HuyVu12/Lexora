<script lang="ts">
	import { t } from '#lib/i18n/index.svelte.js';
	import type { OcrResult } from '#lib/types.js';

	// The mandatory proofreading step after OCR: each page image beside its editable text. The draft is made from
	// `texts` only after the reviewer ticks `proofread`, because evidence offsets anchor to exactly this text.
	let { result, texts = $bindable(), proofread = $bindable(false) }: { result: OcrResult; texts: string[]; proofread: boolean } = $props();
	let zoomed = $state<number[]>([]);
	const toggle = (page: number) => (zoomed = zoomed.includes(page) ? zoomed.filter((p) => p !== page) : [...zoomed, page]);
	const low = $derived(result.pages.filter((p) => p.low).map((p) => p.page));
</script>

<section class="proof" aria-labelledby="ocr-proof-title">
	<h3 class="heading" id="ocr-proof-title">{t('ocr.proof.title')}</h3>
	<p class="notice warn small">{t('ocr.proof.lead')}</p>
	<p class="small muted">{t('ocr.proof.engine', { engine: result.engine, n: result.pages.length })}{#if low.length}{' '}<strong>{t('ocr.proof.low', { pages: low.join(', ') })}</strong>{/if}</p>
	{#each result.pages as p, i (p.page)}
		<div class="page-pair" class:low={p.low}>
			<figure>
				<div class="frame" class:on={zoomed.includes(p.page)}>
					<button type="button" class="zoom" aria-pressed={zoomed.includes(p.page)} aria-label={t('ocr.zoom', { n: p.page })} title={t('ocr.zoom', { n: p.page })} onclick={() => toggle(p.page)}>
						<img src={p.preview} alt={t('ocr.proof.image', { n: p.page })} />
					</button>
				</div>
				<figcaption class="small muted">{t('ocr.proof.page', { n: p.page, score: p.confidence })}</figcaption>
			</figure>
			<label class="field"><span class="visually-hidden">{t('ocr.proof.text', { n: p.page })}</span>
				<textarea lang="vi" spellcheck="false" bind:value={texts[i]} onchange={() => (proofread = false)}></textarea>
			</label>
		</div>
	{/each}
	<label class="check confirm"><input type="checkbox" required bind:checked={proofread} />{t('ocr.proof.confirm')}</label>
</section>

<style>
	.proof {
		display: grid;
		gap: 12px;
	}
	.proof .heading,
	.proof p {
		margin: 0;
	}
	.page-pair {
		display: grid;
		grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
		gap: 12px;
		padding: 12px;
		border: 1px solid var(--rule);
		border-radius: 8px;
		background: var(--paper);
	}
	.page-pair.low {
		border-color: color-mix(in srgb, var(--attention) 55%, white);
	}
	figure {
		margin: 0;
		display: grid;
		gap: 6px;
		align-content: start;
	}
	/* Click the page to read it at 2.5x inside its own scroll box. */
	.frame {
		max-height: 520px;
		overflow: auto;
		border: 1px solid var(--rule);
		background: #fff;
	}
	.zoom {
		display: block;
		width: 100%;
		padding: 0;
		border: 0;
		background: none;
		cursor: zoom-in;
	}
	.frame.on .zoom {
		width: 250%;
		cursor: zoom-out;
	}
	img {
		display: block;
		width: 100%;
	}
	textarea {
		height: 100%;
		min-height: 320px;
		font-family: var(--serif);
		font-size: 15px;
		line-height: 1.55;
	}
	.page-pair .field {
		height: 100%;
	}
	.confirm {
		font-weight: 500;
	}
	@media (max-width: 700px) {
		.page-pair {
			grid-template-columns: minmax(0, 1fr);
		}
		textarea {
			min-height: 240px;
		}
	}
</style>
