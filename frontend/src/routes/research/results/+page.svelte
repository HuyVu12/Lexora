<script module lang="ts">
	import type { KbRunSummary } from '#lib/types.js';
	type Results = { runs: KbRunSummary[]; validator_version: string; folder: string };
	// Reading the run folders takes a few seconds on a cold server: coming back shows the last copy at once.
	let last: Results | null = null;
</script>

<script lang="ts">
	import Skeleton from '#lib/components/Skeleton.svelte';
	import PageGuide from '#lib/components/PageGuide.svelte';
	import Icon from '#lib/components/Icon.svelte';
	import Term from '#lib/components/Term.svelte';
	import Tabs from '#lib/components/Tabs.svelte';
	import MainRun from '#lib/components/results/MainRun.svelte';
	import { api } from '#lib/api.js';
	import { t, formatDate } from '#lib/i18n/index.svelte.js';
	import { session, canSeeResults } from '#lib/session.svelte.js';
	import type { MessageKey } from '#lib/i18n/vi.js';

	let data = $state<Results | null>(last);
	let error = $state('');
	let tab = $state<'main' | 'kb'>('main');

	$effect(() => {
		if (canSeeResults(session.account))
			api<Results>('/api/experiments/kb')
				.then((v) => (data = last = v))
				.catch((e) => (error = e.message));
	});

	const SLOTS = ['actor', 'action', 'object', 'beneficiary', 'recipient', 'conditions', 'exceptions', 'deadlines', 'quantities', 'outcome'];
	const pct = (v: number | null | undefined) => (v === null || v === undefined ? '-' : `${(v * 100).toFixed(1)}%`);
	const num = (v: number) => v.toLocaleString();
	const cost = (v: number | null) => (v ? `${v.toFixed(2)} USD` : '-');
	const stale = $derived(data ? data.runs.filter((r) => r.validator_version && r.validator_version !== data!.validator_version) : []);

	function reason(code: string) {
		const slot = code.replace(/_not_(verbatim|text)$/, '');
		if (slot !== code && SLOTS.includes(slot))
			return t(code.endsWith('_not_text') ? 'results.reason.notText' : 'results.reason.notVerbatim', { slot: t(`slot.${slot}` as MessageKey) });
		return t(`results.reason.${code}` as MessageKey) ?? code;
	}
	function failure(code: string) {
		return t(`results.error.${code}` as MessageKey) ?? code;
	}
	const settings = (r: KbRunSummary) =>
		t('results.settings', { provider: r.provider, effort: r.effort ?? '-', tokens: r.max_tokens ? t('results.maxTokens', { n: num(r.max_tokens) }) : '' });
	// A model run twice (two scopes) is told apart by its run name; every other row shows the model alone.
	const repeated = $derived(new Set((data?.runs ?? []).map((r) => r.model).filter((m, i, all) => all.indexOf(m) !== i)));
	const sorted = (map: Record<string, number>) => Object.entries(map).sort((a, b) => b[1] - a[1]);
</script>

<svelte:head><title>{t('results.title')} · Lexora</title></svelte:head>

<div class="page">
	{#if !canSeeResults(session.account)}
		<h1 class="title">{t('common.forbidden.title')}</h1>
		<p class="lead">{t('common.forbidden.body')}</p>
	{:else}
		<header class="page-head">
			<div>
				<h1 class="title">{t('results.title')}</h1>
				<p class="facts">
					{#if tab === 'main'}
						<span>{t('results.facts.main')}</span>
					{:else if data}
						<span><strong>{data.runs.length}</strong> {t('results.facts.runs', { n: data.runs.length })}</span>
					{:else}
						<span><Skeleton width="90px" height="12px" /></span>
					{/if}
				</p>
			</div>
		</header>
		<PageGuide name="results" steps={2} />

		<Tabs bind:value={tab} label={t('results.tabs')} idPrefix="results-tab" controls="results-panel" tabs={[
			{ id: 'main', label: t('results.tab.main') },
			{ id: 'kb', label: t('results.tab.kb') }
		]} />

		<div class="tab-panel" id="results-panel" role="tabpanel" aria-labelledby="results-tab-{tab}">
		{#if tab === 'main'}
			<MainRun />
		{:else if error}
			<p class="notice error" role="alert">{error}</p>
		{:else if !data}
			<section class="panel" aria-busy="true">
				<span class="visually-hidden" role="status">{t('common.loading')}</span>
				<div class="ghost" aria-hidden="true">
					<span class="ghost-line h"><Skeleton width="260px" height="16px" /></span>
					<span class="ghost-line"><Skeleton width="min(640px, 90%)" height="11px" /></span>
					{#each [0, 1] as table (table)}
						<div class="ghost-table">
							<span class="ghost-row head">{#each { length: 9 } as _, i (i)}<Skeleton width={i ? '64%' : '42%'} height="11px" />{/each}</span>
							{#each [0, 1, 2, 3, 4, 5] as row (row)}
								<span class="ghost-row">{#each { length: 9 } as _, i (i)}<Skeleton width={i ? '52%' : '72%'} height="12px" />{/each}</span>
							{/each}
						</div>
						{#if !table}<Skeleton width="200px" height="13px" />{/if}
					{/each}
					{#each [0, 1, 2, 3] as row (row)}<Skeleton width="300px" height="13px" />{/each}
				</div>
			</section>
		{:else}
			<section class="panel" aria-labelledby="kb-heading">
				<h2 class="heading" id="kb-heading">{t('results.kb.title')}</h2>
				<p class="small muted">{t('results.kb.lead')}</p>
				{#if stale.length}
					<p class="notice warn small">{t('results.stale', { old: stale[0].validator_version ?? '-', now: data.validator_version })}</p>
				{/if}
				{#if !data.runs.length}
					<p class="muted">{t('results.kb.empty', { folder: data.folder })}</p>
				{:else}
					<div class="table-wrap">
						<table>
							<thead>
								<tr>
									<th scope="col">{t('results.col.model')}</th>
									<th scope="col" class="n">{t('results.col.calls')}</th>
									<th scope="col" class="n">{t('results.col.noAnswer')}</th>
									<th scope="col" class="n"><Term key="dk3">{t('results.col.dk3')}</Term></th>
									<th scope="col" class="n"><Term key="dk4">{t('results.col.dk4')}</Term></th>
									<th scope="col" class="n"><Term key="rejected_claims">{t('results.col.rejected')}</Term></th>
									<th scope="col" class="n"><Term key="modality_unverified">{t('results.col.unverified')}</Term></th>
									<th scope="col" class="n"><Term key="planted_errors">{t('results.col.injection')}</Term></th>
									<th scope="col" class="n">{t('results.col.cost')}</th>
								</tr>
							</thead>
							<tbody>
								{#each data.runs as r (r.run)}
									<tr>
										<th scope="row">
											<code title={settings(r)}>{r.model}</code>
											{#if repeated.has(r.model)}<span class="small muted run">{r.run}</span>{/if}
											{#if r.report_stale}<span class="chip warn stale-chip"><Icon name="warn" size={14} />{t('results.reportStale')}</span>{/if}
										</th>
										<td class="n">{r.batches_ok}/{r.batches_attempted}{#if r.batches_planned && r.batches_attempted < r.batches_planned}<span class="small muted sample">{t('results.sample', { n: r.batches_planned })}</span>{/if}</td>
										<td class="n">{r.sentences_without_answer ?? '-'}</td>
										<td class="n">{num(r.dk3_claims)}</td>
										<td class="n">{num(r.dk4_claims)}</td>
										<td class="n">{r.rejected} <span class="muted">({pct(r.rejected_rate)})</span></td>
										<td class="n">{pct(r.modality_unverified_rate)}</td>
										<td class="n">{r.injection ? pct(r.injection.detectable_rate) : '-'}</td>
										<td class="n">{cost(r.cost_usd)}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>

					<div class="details">
						<details class="usage">
							<summary><Icon name="arrow" size={16} />{t('results.usage.title')}</summary>
							<p class="small muted">{t('results.usage.lead')}</p>
							<div class="table-wrap">
								<table>
									<thead>
										<tr>
											<th scope="col">{t('results.col.model')}</th>
											<th scope="col" class="n">{t('results.col.callsMade')}</th>
											<th scope="col" class="n">{t('results.col.callErrors')}</th>
											<th scope="col" class="n">{t('results.col.answered')}</th>
											<th scope="col" class="n">{t('results.col.perSentence')}</th>
											<th scope="col" class="n">{t('results.col.tokensIn')}</th>
											<th scope="col" class="n">{t('results.col.tokensOut')}</th>
											<th scope="col" class="n">{t('results.col.reasoning')}</th>
											<th scope="col" class="n">{t('results.col.perClaim')}</th>
											<th scope="col" class="n">{t('results.col.median')}</th>
											<th scope="col" class="n">{t('results.col.total')}</th>
										</tr>
									</thead>
									<tbody>
										{#each data.runs as r (r.run)}
											<tr>
												<th scope="row"><code>{r.model}</code></th>
												<td class="n">{r.calls_made}</td>
												<td class="n">{pct(r.call_error_rate)}</td>
												<td class="n">{pct(r.sentence_answer_rate)}</td>
												<td class="n">{r.claims_per_sentence === null ? '-' : r.claims_per_sentence.toFixed(2)}</td>
												<td class="n">{num(r.prompt_tokens)}</td>
												<td class="n">{num(r.completion_tokens)}</td>
												<td class="n">{r.reasoning_tokens ? num(r.reasoning_tokens) : '-'}</td>
												<td class="n">{r.completion_tokens_per_claim === null ? '-' : num(Math.round(r.completion_tokens_per_claim))}</td>
												<td class="n">{r.median_call_seconds === null ? '-' : t('results.seconds', { n: r.median_call_seconds })}</td>
												<td class="n">{r.calling_minutes === null ? '-' : t('results.minutes', { n: r.calling_minutes })}</td>
											</tr>
										{/each}
									</tbody>
								</table>
							</div>
						</details>
						{#each data.runs as r (r.run)}
							<details>
								<summary><Icon name="arrow" size={16} />{t('results.details', { model: r.model })}</summary>
								<div class="detail-body">
									<p class="small muted">{settings(r)} · {r.run} · {formatDate(r.created_at)} · {t('results.tokens', { prompt: num(r.prompt_tokens), completion: num(r.completion_tokens), calls: r.calls_made })}</p>
									<div class="cols">
										<div>
											<h3 class="label">{t('results.reasons')}</h3>
											{#if Object.keys(r.reasons).length}
												<ul class="plain">{#each sorted(r.reasons) as [code, n] (code)}<li><span>{reason(code)}</span><strong>{n}</strong></li>{/each}</ul>
											{:else}
												<p class="small">{t('results.reasons.none')}</p>
											{/if}
											{#if r.rejection_explained && r.rejected}
												<h3 class="label">{t('results.explained')}</h3>
												<ul class="plain">
													{#each sorted(r.rejection_explained.categories) as [code, n] (code)}
														<li><span>{t(`results.explained.${code}` as MessageKey) ?? code}</span><strong>{n}</strong><span class="small muted">{pct(n / r.rejected)}</span></li>
													{/each}
												</ul>
												<p class="small muted explained-note">{t('results.explained.note')}</p>
											{/if}
											<h3 class="label">{t('results.errors')}</h3>
											{#if Object.keys(r.call_errors).length}
												<ul class="plain">{#each sorted(r.call_errors) as [code, n] (code)}<li><span>{failure(code)}</span><strong>{n}</strong></li>{/each}</ul>
											{:else}
												<p class="small">{t('results.errors.none')}</p>
											{/if}
										</div>
										<div>
											<h3 class="label"><Term key="planted_errors">{t('results.injection.title')}</Term></h3>
											{#if r.injection}
												<p class="small">{t('results.injection.summary', { detect: pct(r.injection.detectable_rate), semantic: pct(r.injection.semantic_rate), fr: pct(r.injection.false_reject_rate), n: r.injection.clean_claims })}</p>
												<ul class="plain">
													{#each Object.entries(r.injection.by_type) as [name, v] (name)}
														<li class:semantic={!v.expected_detectable}><span><code>{name}</code></span><strong>{pct(v.detection_rate)}</strong><span class="small muted">{v.injected}</span></li>
													{/each}
												</ul>
											{:else}
												<p class="small muted">{t('results.injection.none')}</p>
											{/if}
										</div>
									</div>
								</div>
							</details>
						{/each}
					</div>
				{/if}
				<p class="small muted">{t('results.source', { v: data.validator_version })} <code>{data.folder}</code>. {t('results.refresh')} <code>python -m legal_ai.cli kb-compare</code></p>
			</section>
		{/if}
		</div>
	{/if}
</div>

<style>
	.tab-panel {
		display: grid;
		gap: 16px;
		margin-top: 16px;
	}
	.tab-panel > * {
		min-width: 0;
	}
	.ghost {
		display: grid;
		gap: 12px;
	}
	/* Each placeholder line is as tall as the text line it stands for, so the table starts where it will. */
	.ghost-line {
		display: flex;
		align-items: center;
		height: 20px;
	}
	.ghost-line.h {
		height: 22px;
	}
	.ghost-table {
		display: grid;
	}
	.ghost-row {
		display: grid;
		grid-template-columns: 1.6fr repeat(8, minmax(0, 1fr));
		gap: 12px;
		align-items: center;
		justify-items: end;
		height: 46px;
		border-bottom: 1px solid var(--rule);
	}
	.ghost-row > :global(:first-child) {
		justify-self: start;
	}
	.ghost-row.head {
		height: 40px;
		border-bottom-color: var(--rule-strong);
	}
	.panel {
		display: grid;
		gap: 12px;
	}
	.panel > p {
		margin: 0;
	}
	.table-wrap {
		overflow-x: auto;
	}
	table {
		width: 100%;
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
	}
	tbody th {
		font-weight: 500;
	}
	/* The cell stays a table cell (so its rule lines up with the row); a stale chip stacks under the name. */
	tbody th > code,
	tbody th > .run {
		display: block;
	}
	tbody th > .run {
		margin-top: 2px;
		font-weight: 400;
	}
	tbody th code {
		white-space: nowrap;
	}
	.n {
		text-align: right;
		font-variant-numeric: tabular-nums;
	}
	td.n {
		white-space: nowrap;
	}
	thead th {
		vertical-align: bottom;
	}
	.sample {
		display: block;
		white-space: nowrap;
	}
	.stale-chip {
		justify-self: start;
		display: inline-flex;
		align-items: center;
		gap: 4px;
		margin-top: 4px;
		white-space: normal;
		font-weight: 400;
	}
	.usage {
		display: grid;
		gap: 10px;
	}
	.usage > p {
		margin: 0;
	}
	.details {
		display: grid;
		gap: 6px;
	}
	summary {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		cursor: pointer;
		font-weight: 500;
	}
	details[open] summary :global(svg) {
		transform: rotate(90deg);
	}
	.detail-body {
		display: grid;
		gap: 10px;
		padding: 10px 0 14px 22px;
	}
	.detail-body p {
		margin: 0;
	}
	.cols {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 24px;
	}
	.plain {
		list-style: none;
		margin: 4px 0 12px;
		padding: 0;
		display: grid;
		gap: 4px;
		font-size: 14px;
	}
	.plain li {
		display: grid;
		grid-template-columns: minmax(0, 1fr) auto 3.25rem;
		gap: 10px;
		align-items: baseline;
		font-variant-numeric: tabular-nums;
	}
	.plain li > :first-child {
		overflow-wrap: anywhere;
	}
	.plain li > :nth-child(3) {
		text-align: right;
	}
	.detail-body p.explained-note {
		margin: -4px 0 14px;
	}
	.plain li:not(:has(:nth-child(3))) {
		grid-template-columns: minmax(0, 1fr) auto;
	}
	.semantic code {
		color: var(--muted);
	}
	@media (max-width: 800px) {
		.cols {
			grid-template-columns: 1fr;
		}
	}
</style>
