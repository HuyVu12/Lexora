<script module lang="ts">
	import type { MainRunView } from '#lib/types.js';
	type Data = { main: MainRunView | null; folder: string };
	// Coming back to the tab shows the last copy at once.
	let last: Data | null = null;
</script>

<script lang="ts">
	import Skeleton from '#lib/components/Skeleton.svelte';
	import Icon from '#lib/components/Icon.svelte';
	import Term from '#lib/components/Term.svelte';
	import { api } from '#lib/api.js';
	import { t, i18n } from '#lib/i18n/index.svelte.js';
	import type { MessageKey } from '#lib/i18n/vi.js';
	import type { MainRunPair } from '#lib/types.js';

	let data = $state<Data | null>(last);
	let error = $state('');
	$effect(() => {
		api<Data>('/api/experiments/main')
			.then((v) => (data = last = v))
			.catch((e) => (error = e.message));
	});

	const CONDITIONS = ['DK1', 'DK2', 'DK3', 'DK4'] as const;
	const SCOPES = ['pooled_hard', 'lookup', 'cases', 'conflict', 'complex', 'validity', 'pooled_outcome_sets'];
	// Metric id in the run files -> message key, in the order the table shows them (retrieval, then answers, then citations).
	const METRICS: Record<string, string> = {
		'retrieval.leaf_recall_tau1.0_at_tokens@3000': 'recall',
		'retrieval.stale_context_at_tokens@3000': 'stale',
		'judge.correctness': 'correctness',
		'judge.strict_success': 'strict',
		'judge.outcome': 'outcome',
		'judge.issues': 'issues',
		'answer.citation_gold_char_precision': 'precision',
		'answer.single_leaf_citation_rate': 'singleLeaf',
		'answer.cited_tokens_per_statement': 'citedTokens'
	};
	const ORDER = Object.keys(METRICS);
	const LOWER_BETTER = new Set(['stale', 'citedTokens']);
	const ALPHA = 0.05;

	let scope = $state('pooled_hard');
	const main = $derived(data?.main ?? null);
	const scopes = $derived(main ? SCOPES.filter((id) => main.scopes.some((s) => s.id === id)) : []);
	const metrics = $derived(
		(main?.scopes.find((s) => s.id === scope)?.metrics ?? []).filter((m) => METRICS[m.id]).sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id))
	);
	const noise = $derived((main?.noise?.scopes[scope] ?? []).filter((m) => METRICS[m.id]).sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id)));
	const questions = $derived(metrics[0] ? Math.max(...CONDITIONS.map((c) => metrics[0].scored[c] ?? 0)) : 0);

	const locale = $derived(i18n.locale === 'vi' ? 'vi-VN' : 'en-GB');
	const label = (id: string) => t(`results.main.metric.${METRICS[id]}` as MessageKey);
	const fmt = (v: number | null | undefined, id = '') =>
		v === null || v === undefined ? '-' : v.toLocaleString(locale, { minimumFractionDigits: METRICS[id] === 'citedTokens' ? 1 : 3, maximumFractionDigits: METRICS[id] === 'citedTokens' ? 1 : 3 });
	const signed = (v: number, id = '') => (v > 0 ? '+' : v < 0 ? '−' : '') + fmt(Math.abs(v), id);
	const p = (v: number) => (v < 0.001 ? `< ${fmt(0.001)}` : fmt(v));
	const pairName = (pair: string) => pair.split(':').map((c) => c.replace('DK', 'ĐK')).join(' → ');
	const significant = (pairs: MainRunPair[]) => pairs.filter((x) => x.p_holm < ALPHA);
	const ci = (x: MainRunPair, id: string) => `[${signed(x.ci95[0], id)}; ${signed(x.ci95[1], id)}]`;
</script>

{#snippet head(first: string)}
	<thead>
		<tr>
			<th scope="col">{first}</th>
			<th scope="col" class="n">ĐK1</th>
			<th scope="col" class="n">ĐK2</th>
			<th scope="col" class="n"><Term key="dk3">ĐK3</Term></th>
			<th scope="col" class="n"><Term key="dk4">ĐK4</Term></th>
			<th scope="col" class="sig">{t('results.main.col.significant')}</th>
		</tr>
	</thead>
{/snippet}

{#snippet chips(pairs: MainRunPair[], id: string)}
	{@const found = significant(pairs)}
	{#if found.length}
		<ul class="chips">
			{#each found as x (x.pair)}
				<li class="chip" title="{t('results.main.col.ci')} {ci(x, id)}">
					<span>{pairName(x.pair)}</span><strong>{signed(x.difference, id)}</strong><span class="muted">p {p(x.p_holm)}</span>
				</li>
			{/each}
		</ul>
	{:else}
		<span class="muted">{t('results.main.none')}</span>
	{/if}
{/snippet}

{#if error}
	<p class="notice error" role="alert">{error}</p>
{:else if !data}
	<section class="panel" aria-busy="true">
		<span class="visually-hidden" role="status">{t('common.loading')}</span>
		<div class="ghost" aria-hidden="true">
			<Skeleton width="320px" height="16px" />
			<Skeleton width="min(640px, 90%)" height="11px" />
			<Skeleton width="min(520px, 80%)" height="28px" />
			{#each [0, 1, 2, 3, 4, 5] as row (row)}<Skeleton width="100%" height="14px" />{/each}
		</div>
	</section>
{:else if !main}
	<section class="panel">
		<p class="muted">{t('results.main.empty', { folder: data.folder })}</p>
	</section>
{:else}
	<section class="panel" aria-labelledby="main-heading">
		<h2 class="heading" id="main-heading">{t('results.main.title')}</h2>
		<p class="small muted lead">{t('results.main.lead')}</p>

		<div class="toolbar">
			<div class="segmented" role="group" aria-label={t('results.main.scopes')}>
				{#each scopes as id (id)}
					<button type="button" aria-pressed={scope === id} onclick={() => (scope = id)}>{t(`results.main.scope.${id}` as MessageKey)}</button>
				{/each}
			</div>
			<span class="small muted"><Term key="held_out">{t('results.main.questions', { n: questions })}</Term></span>
		</div>

		<div class="table-wrap">
			<table>
				{@render head(t('results.main.col.metric'))}
				<tbody>
					{#each metrics as m (m.id)}
						<tr>
							<th scope="row">
								{label(m.id)}
								{#if LOWER_BETTER.has(METRICS[m.id])}<span class="small muted hint">{t('results.main.lowerBetter')}</span>{/if}
							</th>
							{#each CONDITIONS as c (c)}<td class="n">{fmt(m.values[c], m.id)}</td>{/each}
							<td class="sig">{@render chips(m.pairs, m.id)}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>

		<details>
			<summary><Icon name="arrow" size={16} />{t('results.main.pairs')}</summary>
			<p class="small muted">{t('results.main.pairs.lead')}</p>
			<div class="table-wrap">
				<table>
					<thead>
						<tr>
							<th scope="col">{t('results.main.col.metric')}</th>
							<th scope="col">{t('results.main.col.pair')}</th>
							<th scope="col" class="n">{t('results.main.col.difference')}</th>
							<th scope="col" class="n">{t('results.main.col.ci')}</th>
							<th scope="col" class="n">{t('results.main.col.p')}</th>
							<th scope="col" class="n">{t('results.main.col.pHolm')}</th>
						</tr>
					</thead>
					<tbody>
						{#each metrics as m (m.id)}
							{#each m.pairs as x, i (x.pair)}
								<tr class:significant={x.p_holm < ALPHA} class:first={i === 0}>
									{#if i === 0}<th scope="rowgroup" rowspan={m.pairs.length}>{label(m.id)}</th>{/if}
									<td>{pairName(x.pair)}</td>
									<td class="n">{signed(x.difference, m.id)}</td>
									<td class="n">{ci(x, m.id)}</td>
									<td class="n">{p(x.p_value)}</td>
									<td class="n"><strong class="p-holm">{p(x.p_holm)}</strong></td>
								</tr>
							{/each}
						{/each}
					</tbody>
				</table>
			</div>
		</details>

		<details>
			<summary><Icon name="arrow" size={16} />{t('results.main.metrics')}</summary>
			<dl class="metrics">
				{#each metrics as m (m.id)}
					<dt>{label(m.id)}</dt>
					<dd class="small muted">{t(`results.main.metric.${METRICS[m.id]}.d` as MessageKey)}</dd>
				{/each}
			</dl>
		</details>
	</section>

	{#if main.noise}
		<section class="panel" aria-labelledby="noise-heading">
			<h2 class="heading" id="noise-heading">{t('results.main.noise')}</h2>
			<p class="small muted lead">{t('results.main.noise.lead')}</p>
			{#if !noise.length}
				<p class="muted">{t('results.main.noise.none')}</p>
			{:else}
				<div class="table-wrap">
					<table>
						{@render head(t('results.main.col.metric'))}
						{#each noise as m (m.id)}
							<tbody class="group">
								<tr class="group-head">
									<th scope="rowgroup" colspan="6">{label(m.id)}</th>
								</tr>
								{#each [['first', m.first], ['second', m.second]] as [name, values] (name)}
									<tr>
										<th scope="row" class="sub">{t(`results.main.noise.${name}` as MessageKey)}</th>
										{#each CONDITIONS as c (c)}<td class="n">{fmt((values as Record<string, number>)[c], m.id)}</td>{/each}
										<td></td>
									</tr>
								{/each}
								<tr class="mean">
									<th scope="row" class="sub">{t('results.main.noise.mean')}</th>
									{#each CONDITIONS as c (c)}<td class="n">{fmt(m.mean[c], m.id)}</td>{/each}
									<td class="sig">{@render chips(m.pairs, m.id)}</td>
								</tr>
								<tr>
									<th scope="row" class="sub">{t('results.main.noise.changed')}</th>
									{#each CONDITIONS as c (c)}<td class="n">{m.changed[c]}</td>{/each}
									<td></td>
								</tr>
							</tbody>
						{/each}
					</table>
				</div>
			{/if}
		</section>
	{/if}
	<p class="small muted source">
		{t('results.main.source')} <code>{data.folder}/{main.run}</code>{#if main.noise}, <code>{data.folder}/{main.noise.run}</code>{/if}.
	</p>
{/if}

<style>
	.panel {
		display: grid;
		gap: 12px;
	}
	.panel > p {
		margin: 0;
	}
	/* Grid items default to their content's width: without this the wide tables stretch the page on a phone. */
	.panel > * {
		min-width: 0;
	}
	.ghost {
		display: grid;
		gap: 12px;
	}
	.lead {
		margin: 0;
		max-width: 72ch;
	}
	.toolbar {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 10px 16px;
	}
	.segmented {
		flex-wrap: wrap;
		border-radius: 18px;
	}
	.table-wrap {
		overflow-x: auto;
	}
	/* Wide statistics tables scroll sideways on a phone instead of breaking every label into one word per line. */
	table {
		width: 100%;
		min-width: 760px;
		border-collapse: collapse;
		font-size: 14px;
	}
	th,
	td {
		padding: 10px 12px;
		border-bottom: 1px solid var(--rule);
		text-align: left;
		vertical-align: top;
	}
	thead th {
		font-weight: 500;
		color: var(--ink-2);
		border-bottom: 1px solid var(--rule-strong);
		vertical-align: bottom;
	}
	tbody th {
		font-weight: 500;
	}
	thead th.n {
		width: 84px;
	}
	td {
		white-space: nowrap;
	}
	td.sig {
		white-space: normal;
	}
	.n {
		text-align: right;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
	}
	.hint {
		display: block;
		font-weight: 400;
	}
	.sig {
		min-width: 220px;
	}
	.chips {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.chips .chip {
		display: inline-flex;
		gap: 6px;
		align-items: baseline;
		font-variant-numeric: tabular-nums;
		white-space: nowrap;
	}
	tr.significant td {
		background: var(--desk);
	}
	.p-holm {
		font-weight: 400;
	}
	tr.significant .p-holm {
		font-weight: 600;
	}
	tbody.group .group-head th {
		padding-top: 16px;
		border-bottom: 0;
		color: var(--ink);
	}
	th.sub {
		font-weight: 400;
		color: var(--ink-2);
		padding-left: 24px;
	}
	tr.mean td,
	tr.mean th {
		font-weight: 600;
	}
	tr.mean .chips,
	tr.mean .muted {
		font-weight: 400;
	}
	details summary {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		cursor: pointer;
		font-weight: 500;
	}
	details summary :global(svg) {
		transition: transform var(--dur-fast) var(--ease-out);
	}
	details[open] summary :global(svg) {
		transform: rotate(90deg);
	}
	details > :not(summary) {
		margin-top: 10px;
	}
	.metrics {
		display: grid;
		grid-template-columns: minmax(200px, max-content) 1fr;
		gap: 8px 20px;
		margin: 12px 0 0;
	}
	.metrics dt {
		font-weight: 500;
	}
	.metrics dd {
		margin: 0;
	}
	@media (max-width: 640px) {
		.metrics {
			grid-template-columns: 1fr;
		}
		.metrics dd {
			margin-bottom: 6px;
		}
	}
	.source {
		margin: 0;
	}
</style>
