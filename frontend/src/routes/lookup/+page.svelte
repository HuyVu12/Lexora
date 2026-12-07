<script lang="ts">
	import { page } from '$app/state';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import { api, ApiError } from '#lib/api.js';
	import { formatDay, t } from '#lib/i18n/index.svelte.js';
	import type { MessageKey } from '#lib/i18n/vi.js';
	import { session } from '#lib/session.svelte.js';

	type Doc = { document_id: string; title: string; effective_from: string | null; effective_to: string | null; articles: string[] };
	type Change = { kind: string; effective_from: string; instruction: string; amending_document_id: string; amending_title: string | null; phrases: { old: string; new: string }[] };
	type LookupUnit = { unit_id: string; unit_type: string; label: string; text: string; status: string; changes: Change[]; replacements: { unit_id: string; full: boolean; text: string }[] };
	type Article = { as_of: string; document_id: string; title: string; effective_from: string | null; effective_to: string | null; label: string; units: LookupUnit[]; dates: string[] };

	const today = new Date().toLocaleDateString('sv-SE'); // ISO date in local time
	const query = page.url.searchParams;

	let docs = $state<Doc[] | null>(null);
	let unavailable = $state(false);
	let documentId = $state(query.get('document') ?? '');
	let label = $state(query.get('article') ?? '1');
	let asOf = $state(query.get('date') ?? today);
	let article = $state<Article | null>(null);
	let error = $state('');
	let busy = $state(false);

	const doc = $derived(docs?.find((d) => d.document_id === documentId));
	const changed = $derived(article?.units.filter((u) => u.status !== 'in_force').length ?? 0);
	// The document's own dates decide for every unit at once; only inside them do unit changes count.
	const summary = $derived.by(() => {
		if (!article) return '';
		if (article.effective_from && article.as_of < article.effective_from) return t('lookup.summary.notYet', { from: formatDay(article.effective_from) });
		if (article.effective_to && article.as_of >= article.effective_to) return t('lookup.summary.expired', { to: formatDay(article.effective_to) });
		return changed ? t('lookup.summary', { changed, n: article.units.length }) : t('lookup.summary.none');
	});

	$effect(() => {
		if (!session.account || docs) return;
		api<{ documents: Doc[] }>('/api/statutes')
			.then((r) => {
				docs = r.documents;
				if (!docs.some((d) => d.document_id === documentId)) documentId = docs[0]?.document_id ?? '';
				view();
			})
			.catch((e) => {
				if (e instanceof ApiError && e.status === 503) unavailable = true;
				else error = e.message;
			});
	});

	async function view(event?: SubmitEvent) {
		event?.preventDefault();
		if (!documentId || !label || !asOf) return;
		busy = true;
		error = '';
		const params = new URLSearchParams({ document: documentId, article: label.trim(), as_of: asOf });
		try {
			article = await api<Article>(`/api/statutes/article?${params}`);
			// The address carries the lookup, so a link opens the same Article on the same day.
			history.replaceState(history.state, '', `?${new URLSearchParams({ document: documentId, article: label.trim(), date: asOf })}`);
		} catch (e) {
			article = null;
			error = (e as Error).message;
		}
		busy = false;
	}

	function pick(date: string) {
		asOf = date;
		view();
	}

	const status = (s: string) => t(`lookup.status.${s}` as MessageKey);
	// "Nghị định số 70/2023/NĐ-CP Sửa đổi, bổ sung…" is named by its number alone.
	const short = (title: string) => title.match(/^.*?số \S+/)?.[0] ?? title;
	const dateNote = (d: string) =>
		t(d === article?.effective_from ? 'lookup.date.start' : d === article?.effective_to ? 'lookup.date.end' : 'lookup.date.change');
</script>

<svelte:head><title>{t('lookup.title')} · Lexora</title></svelte:head>

<div class="page">
	<header class="page-head">
		<div>
			<h1 class="title">{t('lookup.title')}</h1>
			<p class="lead muted">{t('lookup.lead')}</p>
		</div>
	</header>

	{#if unavailable}
		<p class="notice warn">{t('lookup.unavailable')}</p>
	{:else}
		<form class="panel controls" onsubmit={view}>
			<label class="field document"><span>{t('lookup.document')}</span>
				<select bind:value={documentId} disabled={!docs}>
					{#each docs ?? [] as d (d.document_id)}<option value={d.document_id}>{d.title}</option>{/each}
				</select>
			</label>
			<label class="field"><span>{t('lookup.article')}</span>
				<input list="article-labels" required maxlength="12" bind:value={label} />
				<datalist id="article-labels">{#each doc?.articles ?? [] as a (a)}<option value={a}></option>{/each}</datalist>
			</label>
			<label class="field"><span>{t('lookup.date')}</span><input type="date" required bind:value={asOf} /></label>
			<button class="btn primary" type="submit" disabled={busy || !docs}>{t('lookup.view')}</button>
		</form>

		{#if error}
			<p class="notice error" role="alert">{error}</p>
		{:else if !article}
			<div class="sheet statute" aria-busy="true">
				<Skeleton width="40%" height="22px" />
				{#each [0, 1, 2] as i (i)}<p><Skeleton width="100%" height="14px" /><Skeleton width="80%" height="14px" /></p>{/each}
			</div>
		{:else}
			<div class="result" aria-live="polite">
				<div class="sheet statute">
					<p class="where small muted">
						{short(article.title)} ·
						{article.effective_to
							? t('lookup.rangeTo', { from: formatDay(article.effective_from ?? ''), to: formatDay(article.effective_to) })
							: t('lookup.range', { from: formatDay(article.effective_from ?? '') })}
					</p>
					<p class="summary">{summary}</p>
					{#each article.units as u (u.unit_id)}
						<div class="unit {u.unit_type}" class:gone={u.status === 'repealed' || u.status === 'expired'} class:pending={u.status === 'not_yet_effective'}>
							<p class="text serif" lang="vi">
								{#if u.status !== 'in_force'}<span class="chip state {u.status}">{status(u.status)}</span>{/if}{u.text.trim()}
							</p>
							{#each u.changes as c, i (i)}
								<p class="change small">
									{t(`lookup.change.${c.kind}` as MessageKey, { date: formatDay(c.effective_from) })}
									{t('lookup.change.by', { title: short(c.amending_title ?? c.amending_document_id) })}
								</p>
								{#each c.phrases as p, j (j)}
									<p class="small phrase serif" lang="vi"><del>{p.old}</del> → <ins>{p.new}</ins></p>
								{/each}
							{/each}
							{#if u.changes.length}
								<details class="detail">
									<summary class="small">{t('lookup.change.show')}</summary>
									{#each u.replacements as r (r.unit_id)}
										<p class="label">{t('lookup.change.newText')}</p>
										<p class="serif" lang="vi">{r.text.trim()}</p>
									{/each}
									<p class="label">{t('lookup.change.instruction')}</p>
									{#each u.changes as c, i (i)}<p class="serif muted" lang="vi">“{c.instruction}” ({short(c.amending_title ?? c.amending_document_id)})</p>{/each}
								</details>
							{/if}
						</div>
					{/each}
				</div>
				<aside class="panel dates">
					<h2 class="heading">{t('lookup.dates')}</h2>
					<p class="small muted">{t('lookup.dates.hint')}</p>
					<ul>
						{#each article.dates as d (d)}
							<li>
								<button type="button" class="date" aria-pressed={d === asOf} onclick={() => pick(d)}><strong>{formatDay(d)}</strong><span>{dateNote(d)}</span></button>
							</li>
						{/each}
					</ul>
				</aside>
			</div>
		{/if}
		<p class="disclaimer small muted">{t('lookup.disclaimer')}</p>
	{/if}
</div>

<style>
	.lead {
		max-width: 68ch;
	}
	.controls {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 120px 180px auto;
		gap: 16px;
		align-items: end;
		margin-bottom: 24px;
	}
	.result {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 240px;
		gap: 24px;
		align-items: start;
	}
	.statute {
		padding: 28px 32px;
	}
	.where {
		margin: 0 0 4px;
	}
	.summary {
		margin: 0 0 20px;
		color: var(--ink-2);
	}
	.unit {
		padding: 6px 0;
	}
	.unit.clause {
		padding-left: 16px;
	}
	.unit.point {
		padding-left: 36px;
	}
	.unit .text {
		margin: 0;
		font-size: 17px;
		line-height: 1.6;
		white-space: pre-line;
	}
	.unit.article .text {
		font-weight: 600;
	}
	.unit.pending .text {
		color: var(--muted);
	}
	.unit.gone .text {
		color: var(--muted);
		text-decoration: line-through;
		text-decoration-color: color-mix(in srgb, var(--muted) 60%, transparent);
	}
	.state {
		margin-right: 8px;
		vertical-align: 2px;
		font-family: var(--sans);
		font-weight: 500;
		text-decoration: none;
		display: inline-flex;
	}
	.state.amended {
		border-color: color-mix(in srgb, var(--attention) 45%, white);
		color: var(--attention);
	}
	.state.repealed,
	.state.expired {
		border-color: color-mix(in srgb, var(--reject) 45%, white);
		color: var(--reject);
	}
	.change,
	.phrase {
		margin: 4px 0 0;
		color: var(--ink-2);
	}
	.detail {
		margin-top: 4px;
	}
	.detail summary {
		width: fit-content;
		color: var(--ink-2);
		cursor: pointer;
	}
	.detail summary:hover {
		color: var(--ink);
	}
	.detail > p {
		margin: 6px 0 0;
		padding-left: 12px;
		border-left: 2px solid var(--rule-strong);
		font-size: 15px;
		line-height: 1.55;
	}
	.detail > .label {
		margin-top: 10px;
		border-left: 0;
		padding-left: 0;
		font-size: 13px;
	}
	del {
		color: var(--reject);
	}
	ins {
		color: var(--approve);
		text-decoration: none;
		font-weight: 500;
	}
	.dates ul {
		display: grid;
		gap: 4px;
		margin: 12px -10px 0;
		padding: 0;
		list-style: none;
	}
	.date {
		display: grid;
		width: 100%;
		padding: 6px 10px;
		border: 0;
		border-radius: var(--r-control);
		background: none;
		font: inherit;
		text-align: left;
		cursor: pointer;
		transition: background-color var(--dur-fast) ease;
	}
	.date span {
		font-size: 13px;
		color: var(--muted);
	}
	.date:hover {
		background: var(--desk);
	}
	.date[aria-pressed='true'] {
		background: var(--desk);
		box-shadow: inset 2px 0 0 var(--graphite);
	}
	.date:focus-visible {
		outline: 2px solid var(--focus);
	}
	.disclaimer {
		max-width: 90ch;
		margin: 24px 0 0;
	}
	@media (max-width: 960px) {
		.controls {
			grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
		}
		.controls .document {
			grid-column: 1 / -1;
		}
		.result {
			grid-template-columns: minmax(0, 1fr);
		}
		.dates {
			order: -1;
		}
		.statute {
			padding: 20px;
		}
	}
</style>
