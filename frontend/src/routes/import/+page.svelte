<script lang="ts">
	import PageGuide from '#lib/components/PageGuide.svelte';
	import StepTag from '#lib/components/StepTag.svelte';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import Steps from '#lib/components/Steps.svelte';
	import Term from '#lib/components/Term.svelte';
	import Icon from '#lib/components/Icon.svelte';
	import CatalogSearch from '#lib/components/CatalogSearch.svelte';
	import ArticlePicker from '#lib/components/ArticlePicker.svelte';
	import ConfirmDialog from '#lib/components/ConfirmDialog.svelte';
	import { ACCEPT, IMAGE_ACCEPT, isImage, toBase64 } from '#lib/files.js';
	import OcrProof from '#lib/components/OcrProof.svelte';
	import { api } from '#lib/api.js';
	import { loadAppState } from '#lib/app-state.svelte.js';
	import { t, formatDay } from '#lib/i18n/index.svelte.js';
	import { session, canReview } from '#lib/session.svelte.js';
	import { notify, act } from '#lib/toast.svelte.js';
	import type { AppState, CatalogEntry, CorpusListing, OcrResult, SourceEntry, VbplImport } from '#lib/types.js';

	const MAX_FILE = 20_000_000;
	const MAX_ARTICLES = 60;

	let app = $state<AppState | null>(null);
	let sources = $state<SourceEntry[]>([]);
	let source = $state<'library' | 'catalog' | 'link' | 'file' | 'paste'>('file');
	let listing = $state<CorpusListing | null>(null);
	let reference = $state('');
	let fetched = $state<VbplImport | null>(null);
	let chosen = $state<string[]>([]);
	let file = $state<File | null>(null);
	let useOcr = $state(false);
	let ocr = $state<OcrResult | null>(null);
	let ocrTexts = $state<string[]>([]);
	let proofread = $state(false);
	let reading = $state(false);
	let confirmOpen = $state(false);
	let pending = $state<{ reference: string; label: string } | null>(null);
	let sourceId = $state('');
	let title = $state('');
	let text = $state('');
	let synthetic = $state(false);
	let mode = $state<'new' | 'merge'>('new');
	let kbId = $state('');
	let name = $state('');
	let description = $state('');
	let dataClass = $state<'private' | 'public'>('private');
	let extraction = $state<'rules' | 'llm'>('rules');
	let busy = $state(false);

	$effect(() => {
		if (!canReview(session.account)) return;
		Promise.all([loadAppState(), api<{ entries: SourceEntry[] }>('/api/sources'), api<CorpusListing>('/api/corpora')])
			.then(([s, lib, corpora]) => {
				app = s;
				sources = lib.entries;
				listing = corpora;
				if (corpora.catalog && corpora.vbpl_enabled) source = 'catalog';
				else if (sources.length) source = 'library';
				if (sources.length) sourceId = sources[0].id;
				const preset = page.url.searchParams.get('kb');
				if (preset && s.knowledge_bases.some((k) => k.id === preset)) {
					mode = 'merge';
					kbId = preset;
				} else kbId = s.knowledge_bases[0]?.id ?? '';
			})
			.catch((e) => notify(e.message, true));
	});

	const kbs = $derived(app?.knowledge_bases ?? []);
	const targetPublic = $derived(mode === 'new' ? dataClass === 'public' : kbs.find((k) => k.id === kbId)?.data_class === 'public');
	const aiAllowed = $derived(!!app?.extraction_model && targetPublic);
	$effect(() => {
		if (!aiAllowed) extraction = 'rules';
	});

	// Recorded with the published document so readers know its text came from OCR.
	const ocrNote = (r: OcrResult) => {
		const scores = r.pages.map((p) => p.confidence);
		return { engine: r.engine, pages: scores.length, mean_confidence: scores.reduce((a, b) => a + b, 0) / scores.length, min_confidence: Math.min(...scores) };
	};

	function pickFile(event: Event) {
		file = (event.currentTarget as HTMLInputElement).files?.[0] ?? null;
		ocr = null;
		proofread = false;
		useOcr = !!file && isImage(file.name);
		if (file && file.size > MAX_FILE) {
			notify({ key: 'corpus.file.tooBig' }, true);
			file = null;
		}
		if (file && !title) title = file.name.replace(/\.[^.]+$/, '');
	}

	// vbpl.vn: one confirmed fetch returns the article outline; the draft is cut from the chosen articles.
	function askFetch(ref: string, label: string) {
		pending = { reference: ref, label };
		confirmOpen = true;
	}
	async function fetchDocument() {
		if (!pending) return;
		const ref = pending.reference;
		busy = true;
		await act(async () => {
			fetched = await api<VbplImport>('/api/import/vbpl', { reference: ref, confirm: true });
			chosen = [];
		});
		busy = false;
		pending = null;
	}
	const ready = $derived(
		source === 'catalog' || source === 'link'
			? !!fetched && chosen.length > 0 && chosen.length <= MAX_ARTICLES
			: source === 'file'
				? !!file && !!title.trim() && (!useOcr || (!!ocr && proofread && ocrTexts.join('').trim().length > 0))
				: true
	);

	// AI extraction sends text out, so it waits for one confirmation naming the model and what is sent.
	let aiConfirmOpen = $state(false);
	let aiConfirmed = false;
	const confirmAi = () => {
		aiConfirmed = true;
		(document.getElementById('import-form') as HTMLFormElement | null)?.requestSubmit();
	};

	// OCR runs locally on the server; its text only becomes a draft after the proofreading step below.
	async function readScan() {
		reading = true;
		proofread = false;
		await act(async () => {
			ocr = await api<OcrResult>('/api/ocr', { filename: file!.name, content_base64: toBase64(await file!.arrayBuffer()) });
			ocrTexts = ocr.pages.map((p) => p.text);
		});
		reading = false;
	}

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (extraction === 'llm' && !aiConfirmed) {
			aiConfirmOpen = true;
			return;
		}
		aiConfirmed = false;
		busy = true;
		await act(async () => {
			const target = mode === 'new' ? { mode: 'new', name, description, data_class: dataClass } : { mode: 'merge', kb_id: kbId };
			let made: { id: string };
			if (source === 'library') made = await api('/api/prepare-source', { source_id: sourceId, target, extraction });
			else if (source === 'catalog' || source === 'link')
				made = await api('/api/prepare-vbpl', { vbpl_id: fetched!.vbpl_id, source_sha256: fetched!.source_sha256, article_ids: chosen, target, extraction });
			else if (source === 'file' && useOcr)
				made = await api('/api/prepare', { title, text: ocrTexts.join(''), synthetic, target, extraction, ocr: ocrNote(ocr!) });
			else if (source === 'file')
				made = await api('/api/prepare-file', { filename: file!.name, content_base64: toBase64(await file!.arrayBuffer()), title, synthetic, target, extraction });
			else made = await api('/api/prepare', { title, text, synthetic, target, extraction });
			await goto(`/drafts/${made.id}`);
		});
		busy = false;
	}
</script>

<svelte:head><title>{t('import.title')} · Lexora</title></svelte:head>

<div class="page narrow">
	{#if !canReview(session.account)}
		<h1 class="title">{t('common.forbidden.title')}</h1>
		<p class="lead">{t('common.forbidden.body')}</p>
	{:else}
		<Steps current={1} />
		<header class="page-head">
			<div>
				<h1 class="title">{t('import.title')}</h1>
			</div>
		</header>
		<PageGuide name="import" steps={4} />

		<form class="stack" id="import-form" onsubmit={submit}>
			<fieldset class="panel" data-tour="import-source">
				<legend class="heading"><StepTag n={1} />{t('import.source.title')}</legend>
				<div class="choices">
					{#if listing?.catalog}
						<label class="choice"><input type="radio" name="source" value="catalog" bind:group={source} /><strong>{t('import.source.catalog')}</strong><span>{t('import.source.catalogHint')}</span></label>
					{/if}
					{#if listing?.vbpl_enabled}
						<label class="choice"><input type="radio" name="source" value="link" bind:group={source} /><strong>{t('import.source.link')}</strong><span>{t('import.source.linkHint')}</span></label>
					{/if}
					{#if sources.length}
						<label class="choice"><input type="radio" name="source" value="library" bind:group={source} /><strong>{t('import.source.library')}</strong><span>{t('import.source.libraryHint')}</span></label>
					{/if}
					<label class="choice"><input type="radio" name="source" value="file" bind:group={source} /><strong>{t('import.source.file')}</strong><span>{listing?.ocr_engine ? t('ocr.sourceHint') : t('import.source.fileHint')}</span></label>
					<label class="choice"><input type="radio" name="source" value="paste" bind:group={source} /><strong>{t('import.source.paste')}</strong><span>{t('import.source.pasteHint')}</span></label>
				</div>
				{#if source === 'catalog' || source === 'link'}
					{#if !listing?.vbpl_enabled}<p class="notice warn small">{t('research.vbpl.off')}</p>{/if}
					{#if fetched}
						<div class="fetched">
							<div>
								<p class="serif doc-title">{fetched.metadata.title}</p>
								<p class="small muted">
									{[fetched.metadata.doc_type, fetched.metadata.doc_num, fetched.metadata.effect_status?.name].filter(Boolean).join(' · ')} ·
									<a href={fetched.site_url} target="_blank" rel="noopener noreferrer">vbpl.vn</a> · {t('corpus.doc.accessed', { date: formatDay(fetched.accessed_at) })}
								</p>
							</div>
							<button type="button" class="btn quiet small" onclick={() => { fetched = null; chosen = []; }}>{t('import.pick.other')}</button>
						</div>
						<p class="small">{t('import.pick.lead')}</p>
						<div data-tour="import-articles"><ArticlePicker articles={fetched.articles} bind:selected={chosen} max={MAX_ARTICLES} /></div>
					{:else if source === 'catalog'}
						<div data-tour="import-catalog"><CatalogSearch canFetch={!!listing?.vbpl_enabled} {busy} onpick={(r: CatalogEntry) => askFetch(r.vbpl_id, r.title)} /></div>
					{:else}
						<div class="fields">
							<label class="field"><span>{t('corpus.link.label')}</span><input bind:value={reference} placeholder="https://vbpl.vn/van-ban/chi-tiet/…" /><span class="hint">{t('corpus.link.hint')}</span></label>
							<div><button type="button" class="btn" disabled={busy || !reference.trim() || !listing?.vbpl_enabled} onclick={() => askFetch(reference.trim(), reference.trim())}><Icon name="globe" />{t('corpus.fetch')}</button></div>
						</div>
					{/if}
				{:else if source === 'library'}
					<div class="sources">
						{#each sources as s (s.id)}
							<label class="choice"><input type="radio" name="libsrc" value={s.id} bind:group={sourceId} /><strong class="serif">{s.title}</strong><span>{t('import.downloaded', { date: formatDay(s.downloaded_at) })}</span></label>
						{/each}
					</div>
				{:else}
					<div class="fields">
						{#if source === 'file'}
							<label class="field"><span>{t('import.file')}</span><input type="file" accept={listing?.ocr_engine ? `${ACCEPT},${IMAGE_ACCEPT}` : ACCEPT} onchange={pickFile} /><span class="hint">{listing?.ocr_engine ? t('ocr.fileHelp') : t('import.fileHelp')}</span></label>
							{#if listing?.ocr_engine && file}
								<label class="check"><input type="checkbox" bind:checked={useOcr} disabled={isImage(file.name)} onchange={() => (ocr = null)} />{t('ocr.use')}</label>
								{#if useOcr}
									<div class="row"><button type="button" class="btn" disabled={reading} onclick={readScan}><Icon name="doc" />{ocr ? t('ocr.again') : t('ocr.run')}</button>{#if reading}<span class="small muted" role="status">{t('ocr.reading')}</span>{/if}</div>
								{/if}
							{/if}
						{/if}
						<label class="field" data-tour="import-doc-title"><span>{t('import.docTitle')}</span><input maxlength="200" required bind:value={title} /></label>
						{#if source === 'paste'}
							<label class="field" data-tour="import-paste"><span>{t('import.content')}</span><textarea required placeholder={t('import.contentPh')} bind:value={text}></textarea></label>
						{/if}
						<label class="check"><input type="checkbox" bind:checked={synthetic} />{t('import.synthetic')}</label>
					</div>
					{#if source === 'file' && useOcr && ocr}
						<OcrProof result={ocr} bind:texts={ocrTexts} bind:proofread />
					{/if}
				{/if}
			</fieldset>

			<fieldset class="panel" data-tour="import-target">
				<legend class="heading"><StepTag n={2} />{t('import.target.title')}</legend>
				<div class="choices">
					<label class="choice"><input type="radio" name="target" value="new" bind:group={mode} /><strong>{t('import.target.new')}</strong><span>{t('import.target.newHint')}</span></label>
					<label class="choice"><input type="radio" name="target" value="merge" bind:group={mode} disabled={!kbs.length} /><strong>{t('import.target.merge')}</strong><span>{kbs.length ? t('import.target.mergeHint') : t('import.target.mergeNone')}</span></label>
				</div>
				<div class="fields">
					{#if mode === 'new'}
						<label class="field" data-tour="import-kb-name"><span>{t('import.kbName')}</span><input maxlength="100" required placeholder={t('import.kbNamePh')} bind:value={name} /></label>
						<label class="field"><span>{t('import.kbDesc')} <span class="hint">({t('common.optional')})</span></span><input maxlength="500" bind:value={description} /></label>
						<div class="choices" data-tour="import-dataclass">
							<label class="choice"><input type="radio" name="dataclass" value="private" bind:group={dataClass} /><strong><Term key="private" focusable={false}>{t('import.private')}</Term></strong><span>{t('import.privateHint')}</span></label>
							<label class="choice"><input type="radio" name="dataclass" value="public" bind:group={dataClass} /><strong><Term key="public" focusable={false}>{t('import.public')}</Term></strong><span>{t('import.publicHint')}</span></label>
						</div>
					{:else}
						<label class="field"><span>{t('import.target.kb')}</span>
							<select bind:value={kbId}>{#each kbs as k (k.id)}<option value={k.id}>{k.name} ({t('home.kb.docs', { n: k.documents })})</option>{/each}</select>
						</label>
						<p class="small muted">{t('import.target.preview')}</p>
					{/if}
				</div>
			</fieldset>

			<fieldset class="panel" data-tour="import-method">
				<legend class="heading"><StepTag n={3} />{t('import.method.title')}</legend>
				<p class="small muted">{t('import.method.lead')}</p>
				<div class="choices">
					<label class="choice"><input type="radio" name="method" value="rules" bind:group={extraction} /><strong>{t('import.method.rules')}</strong><span>{t('import.method.rulesHint')}</span></label>
					{#if app?.extraction_model}
						<label class="choice"><input type="radio" name="method" value="llm" bind:group={extraction} disabled={!aiAllowed} /><strong><Term key="ai" focusable={false}>{t('import.method.ai')}</Term></strong><span>{targetPublic ? t('import.method.aiHint', { model: app.extraction_model }) : t('import.method.aiPrivate')}</span></label>
					{/if}
				</div>
			</fieldset>

			<div class="row submit" data-tour="import-submit">
				<button class="btn primary" type="submit" disabled={busy || !ready}><StepTag n={4} compact />{t('import.submit')}</button>
				<span class="small muted">{extraction === 'llm' ? t('import.method.aiNote') : t('import.method.rulesNote')}</span>
			</div>
		</form>
	{/if}
</div>

<ConfirmDialog bind:open={aiConfirmOpen} title={t('import.ai.confirmTitle')} confirmLabel={t('import.ai.confirmGo')} onconfirm={confirmAi}>
	<p>{app?.extraction_via === 'claude' ? t('import.ai.confirmClaude', { model: app?.extraction_model ?? '' }) : t('import.ai.confirmRouter', { model: app?.extraction_model ?? '' })}</p>
	<p class="small muted">{t('import.ai.confirmData')}</p>
	<p class="small muted">{t('import.ai.confirmBudget', { left: app?.extraction_calls_left ?? 0 })}</p>
</ConfirmDialog>

<ConfirmDialog bind:open={confirmOpen} title={t('corpus.confirm.title')} confirmLabel={t('corpus.confirm.go')} onconfirm={fetchDocument}>
	<p>{t('corpus.confirm.body')}</p>
	{#if pending}<p class="serif confirm-target">{pending.label}</p>{/if}
	<p class="small muted">{t('corpus.confirm.note')}</p>
</ConfirmDialog>

<style>
	.narrow {
		max-width: 920px;
	}
	fieldset {
		margin: 0;
		display: grid;
		gap: 12px;
	}
	legend {
		padding: 0;
		float: left;
		width: 100%;
	}
	.sources,
	.fields {
		display: grid;
		gap: 14px;
		max-width: 640px;
	}
	.sources {
		max-width: none;
	}
	.fetched {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		gap: 12px;
		padding: 12px 14px;
		border: 1px solid var(--rule);
		border-radius: var(--r-control);
		background: var(--paper);
	}
	.fetched p {
		margin: 0;
	}
	.doc-title {
		font-size: 1.1rem;
		font-weight: 600;
	}
	.confirm-target {
		font-size: 1.05rem;
		padding: 10px 12px;
		background: var(--desk);
		border-radius: var(--r-control);
	}
	.submit {
		gap: 14px;
	}
	.submit .btn {
		min-height: 44px;
		padding: 0 22px;
	}
</style>
