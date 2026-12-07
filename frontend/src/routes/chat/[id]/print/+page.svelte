<script lang="ts">
	import { page } from '$app/state';
	import Icon from '#lib/components/Icon.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import { api } from '#lib/api.js';
	import { t, formatDate, unitLabel } from '#lib/i18n/index.svelte.js';
	import type { MessageKey } from '#lib/i18n/vi.js';
	import type { ChatSession, Turn } from '#lib/types.js';

	// A document view of one conversation for printing or "Save as PDF"; the Word file comes from the server.
	const id = $derived(page.params.id ?? '');
	let chat = $state<ChatSession | null>(null);
	let error = $state('');
	const now = new Date().toISOString();

	$effect(() => {
		api<ChatSession>(`/api/chat/session?id=${encodeURIComponent(id)}`).then((v) => (chat = v)).catch((e) => (error = e.message));
	});

	const numbers = (turn: Turn) => new Map(turn.citations.map((c, i) => [c.id, i + 1]));
	type Cited = Turn['citations'][number];
	const where = (c: Cited) => [unitLabel(c.evidence.unit_id), c.synthetic ? t('common.synthetic') : ''].filter(Boolean).map((x) => ` · ${x}`).join('');
	const origin = (c: Cited) =>
		[c.sources.map((s) => `${s.kb_name} (${s.revision.slice(0, 12)})`).join('; '), c.source_url?.startsWith('https://') ? c.source_url : ''].filter(Boolean).join(' · ');
	const marks = (turn: Turn, ids: string[]) => ids.map((c) => numbers(turn).get(c)).filter(Boolean).join(', ');
</script>

<svelte:head><title>{chat?.title ?? t('chat.untitled')} · {t('export.title')} · Lexora</title></svelte:head>

<div class="page doc-page">
	<div class="toolbar no-print">
		<a class="btn quiet" href="/chat/{id}"><Icon name="back" />{t('export.back')}</a>
		<span class="row">
			<a class="btn" href="/api/chat/export?id={encodeURIComponent(id)}" download><Icon name="download" />{t('export.docx')}</a>
			<button type="button" class="btn primary" disabled={!chat} onclick={() => window.print()}><Icon name="doc" />{t('export.print')}</button>
		</span>
	</div>

	{#if error}
		<p class="notice error" role="alert">{error}</p>
	{:else if !chat}
		<article class="sheet" aria-busy="true"><Skeleton width="60%" height="28px" /><Skeleton lines={6} height="13px" gap="10px" /></article>
	{:else}
		<article class="sheet">
			<h1 class="title">{chat.title ?? t('chat.untitled')}</h1>
			<p class="meta">{t('export.meta', { date: formatDate(now) })}</p>
			<ul class="meta bases">
				{#each chat.bindings as b (b.kb_id)}<li>{t('export.base', { name: b.kb_name ?? b.kb_id, revision: b.revision_id.slice(0, 12) })}</li>{/each}
			</ul>
			<p class="disclaimer">{t('export.disclaimer')}</p>

			{#each chat.turns as turn, n (turn.id ?? n)}
				<section class="turn">
					<h2>{t('export.question', { n: n + 1 })} <span lang="vi">{turn.question}</span></h2>
					{#if turn.created_at}<p class="meta">{formatDate(turn.created_at)}</p>{/if}
					{#if turn.status !== 'sources_found' && turn.status !== 'answered'}<p class="meta">{t(`chat.status.${turn.status}` as MessageKey)}</p>{/if}
					{#if turn.statements.length}
						<h3>{t('export.answer')}</h3>
						{#each turn.statements as s, i (i)}<p lang="vi">{s.text}{#if marks(turn, s.citation_ids)}&nbsp;<sup>[{marks(turn, s.citation_ids)}]</sup>{/if}</p>{/each}
					{/if}
					{#if turn.citations.length}
						<h3>{t('export.sources')}</h3>
						<ol class="sources">
							{#each turn.citations as c (c.id)}
								<li>
									<p class="where"><strong>{c.title}</strong>{where(c)}</p>
									<blockquote lang="vi">“{c.evidence.quote}”</blockquote>
									<p class="meta">{origin(c)}</p>
								</li>
							{/each}
						</ol>
					{/if}
				</section>
			{/each}
		</article>
	{/if}
</div>

<style>
	.doc-page {
		max-width: 860px;
	}
	.toolbar {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 12px;
		flex-wrap: wrap;
		margin-bottom: 20px;
	}
	.sheet {
		display: grid;
		gap: 10px;
		padding: 48px 56px;
		font-family: var(--serif);
		font-size: 16px;
		line-height: 1.6;
	}
	.sheet p,
	.sheet ul,
	.sheet ol,
	.sheet h2,
	.sheet h3 {
		margin: 0;
	}
	.meta {
		font-family: var(--sans);
		font-size: 13px;
		color: var(--ink-2);
	}
	.bases {
		padding-left: 18px;
	}
	.disclaimer {
		font-family: var(--sans);
		font-size: 13px;
		font-style: italic;
		color: var(--ink-2);
		padding: 10px 14px;
		border-left: 3px solid var(--attention);
		background: var(--desk);
	}
	.turn {
		display: grid;
		gap: 8px;
		padding-top: 22px;
		margin-top: 8px;
		border-top: 1px solid var(--rule);
		break-inside: avoid-page;
	}
	h2 {
		font-size: 19px;
		line-height: 1.4;
	}
	h3 {
		font-family: var(--sans);
		font-size: 14px;
		font-weight: 600;
		margin-top: 6px;
	}
	.sources {
		display: grid;
		gap: 14px;
		padding-left: 22px;
	}
	.sources li {
		break-inside: avoid;
	}
	.where {
		font-family: var(--sans);
		font-size: 14px;
	}
	blockquote {
		margin: 4px 0;
		padding: 2px 0 2px 14px;
		border-left: 2px solid var(--rule-strong);
	}
	.sources .meta {
		overflow-wrap: anywhere;
	}
	@media (max-width: 600px) {
		.sheet {
			padding: 24px 20px;
		}
	}
	@media print {
		.doc-page {
			max-width: none;
			padding: 0;
		}
		.sheet {
			padding: 0;
			border: 0;
			box-shadow: none;
			background: none;
			font-size: 12pt;
		}
		.disclaimer {
			background: none;
		}
	}
</style>
