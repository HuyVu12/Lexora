<script lang="ts">
	import PageGuide from '#lib/components/PageGuide.svelte';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import Icon from '#lib/components/Icon.svelte';
	import Term from '#lib/components/Term.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import ConfirmDialog from '#lib/components/ConfirmDialog.svelte';
	import { api } from '#lib/api.js';
	import { revealItems } from '#lib/motion.js';
	import { t, formatDate, formatDay, unitLabel } from '#lib/i18n/index.svelte.js';
	import { session, canReview } from '#lib/session.svelte.js';
	import { act } from '#lib/toast.svelte.js';
	import type { KbDetail, SourceCheck } from '#lib/types.js';
	import type { MessageKey } from '#lib/i18n/vi.js';

	let kb = $state<KbDetail | null>(null);
	let error = $state('');
	const id = $derived(page.params.id ?? '');
	const published = $derived(page.url.searchParams.get('published') === '1');

	$effect(() => {
		void id;
		kb = null;
		api<KbDetail>(`/api/kb?id=${encodeURIComponent(id)}`).then((v) => (kb = v)).catch((e) => (error = e.message));
	});

	type Doc = KbDetail['documents'][number];
	const fromVbpl = (d: Doc) => /^https:\/\/(www\.)?vbpl\.vn\//.test(d.source_url);
	let checking = $state<Doc | null>(null);
	let confirmCheck = $state(false);
	let busyDoc = $state('');

	function askCheck(d: Doc) {
		checking = d;
		confirmCheck = true;
	}

	const recheck = () =>
		act(async () => {
			const d = checking!;
			busyDoc = d.document_id;
			try {
				const result = await api<SourceCheck>('/api/kb/recheck', { kb_id: id, document_id: d.document_id, confirm: true });
				if (kb) kb.source_checks = { ...kb.source_checks, [d.document_id]: result };
			} finally {
				busyDoc = '';
			}
		});

	// Unit IDs of an imported document start with its upload hash; only the Article/clause/point path is shown.
	const where = (unitId: string) => unitLabel(unitId.split('/').filter((p, i) => i === 0 || /^(article|clause|point)-/.test(p)).join('/'));
	const tone = (c: SourceCheck) => (c.ended ? 'ended' : c.claims.length || c.changed_units.length || c.partly_ended ? 'changed' : 'same');

	const startChat = () =>
		act(async () => {
			const created = await api<{ id: string }>('/api/chat/start', { kb_ids: [id] });
			await goto(`/chat/${created.id}`);
		});
</script>

<svelte:head><title>{kb?.name ?? t('nav.kbs')} · Lexora</title></svelte:head>

<div class="page">
	{#if error}
		<p class="notice error" role="alert">{error}</p>
	{:else if !kb}
		<div aria-busy="true">
			<span class="visually-hidden" role="status">{t('common.loading')}</span>
			<header class="page-head">
				<div class="ghost-head">
					<Skeleton width="min(420px, 70vw)" height="30px" />
					<Skeleton width="min(520px, 80vw)" height="14px" />
					<p class="ghost-facts"><Skeleton width="70px" height="12px" /><Skeleton width="130px" height="12px" /><Skeleton width="80px" height="12px" /><Skeleton width="72px" height="20px" radius="999px" /></p>
				</div>
				<div class="row"><Skeleton width="150px" height="38px" radius="6px" /><Skeleton width="150px" height="38px" radius="6px" /></div>
			</header>
			<div class="cols">
				<section class="panel">
					<Skeleton width="120px" height="16px" />
					<Skeleton width="60%" height="11px" />
					<ul class="docs">
						{#each [0, 1, 2] as i (i)}<li><Skeleton width="34px" height="34px" radius="8px" /><Skeleton width="70%" height="15px" /><Skeleton width="44px" height="12px" /></li>{/each}
					</ul>
				</section>
				<section class="panel">
					<Skeleton width="140px" height="16px" />
					<Skeleton width="72%" height="11px" />
					<div class="ghost-timeline">{#each [0, 1] as i (i)}<Skeleton lines={3} height="11px" gap="8px" last="40%" />{/each}</div>
				</section>
			</div>
		</div>
	{:else}
		{#if published}<p class="notice info published" role="status">{t('kb.published')}</p>{/if}
		<header class="page-head">
			<div>
				<h1 class="title">{kb.name}</h1>
				{#if kb.description}<p class="lead">{kb.description}</p>{/if}
				<p class="facts">
					<span>{t('home.kb.docs', { n: kb.documents.length })}</span>
					<span><Term key="approved">{t('home.kb.norms', { n: kb.approved_claims })}</Term></span>
					<span><Term key="revision">{t('kb.revisions', { n: kb.revisions.length })}</Term></span>
					<span class="chip {kb.data_class}"><Term key={kb.data_class}>{kb.data_class === 'private' ? t('kb.private') : t('kb.public')}</Term></span>
				</p>
			</div>
			<div class="row">
				<a class="btn" href="/kb/{kb.id}/graph"><Icon name="graph" />{t('kb.graph')}</a>
				{#if canReview(session.account)}<a class="btn" href="/import?kb={kb.id}"><Icon name="upload" />{t('kb.importInto')}</a>{/if}
				<button type="button" class="btn primary" disabled={!kb.approved_claims} onclick={startChat}><Icon name="chat" />{t('kb.ask')}</button>
			</div>
		</header>
		<PageGuide name="kb" steps={3} />

		<div class="cols">
			<section class="panel">
				<h2 class="heading">{t('kb.documents')}</h2>
				<p class="small muted">{kb.vbpl_enabled && canReview(session.account) ? t('kb.check.hint') : t('kb.documents.validity')}</p>
				{#if kb.documents.length}
					<ul class="docs" {@attach revealItems({ step: 35, y: 6 })}>
						{#each kb.documents as d, i (i)}
							<li>
								<span class="docicon" title={/^https:\/\//.test(d.source_url) ? undefined : t('kb.uploaded')}><Icon name="doc" /></span>
								<span class="docname"><span class="serif">{d.title}</span>{#if d.synthetic}<span class="chip synthetic">{t('common.synthetic')}</span>{/if}{#if d.capture}<span class="chip attention">{t('kb.ocr')}</span>{/if}</span>
								<span class="docactions">
									{#if /^https:\/\//.test(d.source_url)}<a href={d.source_url} target="_blank" rel="noopener noreferrer">{t('kb.source')}</a>{/if}
									{#if fromVbpl(d) && kb.vbpl_enabled && canReview(session.account)}
										<button type="button" class="btn quiet small" disabled={busyDoc === d.document_id} onclick={() => askCheck(d)}><Icon name="globe" />{t('kb.check.run')}</button>
									{/if}
								</span>
								{#if d.capture}
									<p class="ocrnote small muted">{t('kb.ocr.detail', { engine: d.capture.engine, n: d.capture.pages, low: Math.round(d.capture.min_confidence) })}</p>
								{/if}
								{#if kb.source_checks[d.document_id]}
									{@const c = kb.source_checks[d.document_id]}
									<div class="check {tone(c)}" role="status">
										<p class="verdict">
											<span class="chip {tone(c)}">{t(`kb.check.${tone(c)}` as MessageKey)}</span>
											<span class="small muted">{t('kb.check.when', { date: formatDate(c.checked_at), actor: c.actor })}</span>
										</p>
										{#if c.effect_status || c.effective_to}
											<p class="small">{[t('kb.check.status', { status: c.effect_status ?? '-' }), c.effective_to ? t('kb.check.until', { date: formatDay(c.effective_to) }) : ''].join(' ').trim()}</p>
										{/if}
										{#if c.stale}<p class="small muted">{t('kb.check.stale')}</p>{/if}
										{#if c.partly_ended && !c.ended}<p class="small muted">{t('kb.check.partly')}</p>{/if}
										{#if c.claims.length}
											<details>
												<summary class="small">{t('kb.check.claims', { n: c.claims.length })}</summary>
												<ul class="claims">
													{#each c.claims as claim (claim.id)}<li class="small"><span class="muted">{where(claim.unit_id)}</span> {claim.label}</li>{/each}
												</ul>
											</details>
											{#if canReview(session.account)}<a class="small" href="/import?kb={kb.id}">{t('kb.check.reimport')}</a>{/if}
										{:else if c.changed_units.length}
											<p class="small">{t('kb.check.units', { n: c.changed_units.length })}</p>
										{/if}
									</div>
								{/if}
							</li>
						{/each}
					</ul>
				{:else}<p class="muted">{t('kb.documents.empty')}</p>{/if}
			</section>
			<section class="panel">
				<h2 class="heading">{t('kb.history')}</h2>
				<ol class="timeline" {@attach revealItems({ step: 50, y: 6, delay: 80 })}>
					{#each kb.revisions as r, i (r.id)}
						<li class:current={i === 0}>
							<p><strong>{formatDate(r.created_at)}</strong>{#if i === 0}<span class="chip dark">{t('kb.current')}</span>{/if}</p>
							{#if i > 0 && r.reviewer === kb.revisions[i - 1].reviewer && r.reason === kb.revisions[i - 1].reason}
								<p class="small muted">{t('kb.sameReason')}</p>
							{:else}
								<p class="small">{r.reviewer ? `${r.reviewer}: ${r.reason}` : r.reason}</p>
							{/if}
							{#if canReview(session.account)}<details class="tech"><summary>{t('kb.revisionId')}</summary><p><code>{r.id}</code></p></details>{/if}
						</li>
					{/each}
				</ol>
			</section>
		</div>
	{/if}
</div>

<ConfirmDialog bind:open={confirmCheck} title={t('kb.check.confirmTitle')} confirmLabel={t('kb.check.go')} onconfirm={recheck}>
	<p>{t('kb.check.confirmBody')}</p>
	{#if checking}<p class="serif">{checking.title}</p>{/if}
	<p class="small muted">{t('kb.check.confirmNote')}</p>
</ConfirmDialog>

<style>
	.published {
		margin-bottom: 20px;
	}
	.cols {
		display: grid;
		grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr);
		gap: 20px;
		align-items: start;
	}
	.panel {
		display: grid;
		gap: 8px;
		align-content: start;
	}
	.ghost-head {
		display: grid;
		gap: 12px;
	}
	.ghost-facts {
		display: flex;
		flex-wrap: wrap;
		gap: 6px 18px;
		align-items: center;
	}
	.ghost-timeline {
		display: grid;
		gap: 22px;
		margin-top: 12px;
	}
	.docs {
		list-style: none;
		margin: 8px 0 0;
		padding: 0;
	}
	.docs > li {
		display: grid;
		grid-template-columns: 34px minmax(0, 1fr) auto;
		gap: 12px;
		align-items: center;
		padding: 12px 0;
		border-top: 1px solid var(--rule);
	}
	.docicon {
		width: 34px;
		height: 34px;
		border-radius: 8px;
		display: grid;
		place-items: center;
		background: var(--desk);
	}
	.docactions {
		display: flex;
		gap: 8px;
		align-items: center;
	}
	.ocrnote {
		grid-column: 2 / -1;
		margin: -6px 0 0;
	}
	.check {
		grid-column: 2 / -1;
		display: grid;
		gap: 4px;
		padding: 10px 12px;
		border-left: 3px solid var(--rule-strong);
		background: var(--desk);
		border-radius: 0 6px 6px 0;
	}
	.check.ended {
		border-left-color: var(--reject);
	}
	.check.changed {
		border-left-color: var(--attention);
	}
	.check.same {
		border-left-color: var(--approve);
	}
	.check p {
		margin: 0;
	}
	.verdict {
		display: flex;
		flex-wrap: wrap;
		gap: 6px 10px;
		align-items: center;
	}
	.chip.ended {
		color: var(--reject);
	}
	.chip.changed {
		color: var(--attention);
	}
	.chip.same {
		color: var(--approve);
	}
	.check summary {
		cursor: pointer;
		width: fit-content;
	}
	.claims {
		margin: 6px 0 0;
		padding-left: 18px;
		display: grid;
		gap: 4px;
	}
	.docname {
		display: flex;
		gap: 8px;
		align-items: center;
		flex-wrap: wrap;
		font-size: 16px;
	}
	.timeline {
		list-style: none;
		margin: 8px 0 0;
		padding: 0;
	}
	.timeline li {
		position: relative;
		padding: 0 0 18px 24px;
		display: grid;
		gap: 2px;
	}
	.timeline li::before {
		content: '';
		position: absolute;
		left: 4px;
		top: 7px;
		width: 9px;
		height: 9px;
		border-radius: 50%;
		background: var(--rule-strong);
	}
	.timeline li.current::before {
		background: var(--graphite);
		box-shadow: 0 0 0 3px var(--desk-2);
	}
	.timeline li:not(:last-child)::after {
		content: '';
		position: absolute;
		left: 8px;
		top: 18px;
		bottom: 0;
		width: 1px;
		background: var(--rule);
	}
	.timeline .chip {
		margin-left: 8px;
	}
	code {
		font-size: 12.5px;
		overflow-wrap: anywhere;
	}
	@media (max-width: 900px) {
		.cols {
			grid-template-columns: 1fr;
		}
	}
	@media (max-width: 600px) {
		.check,
		.ocrnote {
			grid-column: 1 / -1;
		}
	}
</style>
