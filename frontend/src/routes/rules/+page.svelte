<script lang="ts">
	import Icon from '#lib/components/Icon.svelte';
	import ConfirmDialog from '#lib/components/ConfirmDialog.svelte';
	import Skeleton from '#lib/components/Skeleton.svelte';
	import { api } from '#lib/api.js';
	import { ACCEPT, toBase64 } from '#lib/files.js';
	import { i18n, t, unitLabel } from '#lib/i18n/index.svelte.js';
	import type { MessageKey } from '#lib/i18n/vi.js';

	type Settings = { model: string | null; effort: string | null; calls_left: number; statutes: boolean };
	type Plan = { clauses: number; calls: number; model: string | null; input_tokens: number; output_tokens: number; cost_usd: number | null };
	type Cite = { unit_id: string; document: string; path: string; text: string };
	type Verdict = 'consistent' | 'conflict' | 'unclear' | 'error';
	type Clause = { index: number; heading: string; text: string; verdict: Verdict; explanation: string; flags: string[]; citations: Cite[] };
	type Result = { clauses: Clause[]; counts: Record<Verdict, number>; calls: number; cost_usd: number };

	// Made-up house rules for trying the check: two clauses break the Labour Code, the others follow it.
	const SAMPLE = `NỘI QUY LAO ĐỘNG (MẪU MINH HỌA, KHÔNG PHẢI NỘI QUY THẬT)
Điều 1. Thời giờ làm việc
1. Thời giờ làm việc bình thường là 8 giờ trong một ngày và 48 giờ trong một tuần, từ thứ Hai đến thứ Bảy.
2. Người lao động làm thêm giờ không quá 40 giờ trong một tháng và 200 giờ trong một năm.
Điều 2. Nghỉ hằng năm
Người lao động làm việc đủ 12 tháng được nghỉ hằng năm 10 ngày làm việc, hưởng nguyên lương.
Điều 3. Xử lý vi phạm
1. Người lao động đi làm muộn quá 3 lần trong tháng bị phạt 500.000 đồng trừ vào lương.
2. Hình thức xử lý kỷ luật lao động gồm khiển trách, kéo dài thời hạn nâng lương không quá 06 tháng, cách chức, sa thải.`;

	let text = $state('');
	let file = $state<File | null>(null);
	let fileInput = $state<HTMLInputElement | null>(null);
	let settings = $state<Settings | null>(null);
	let plan = $state<Plan | null>(null);
	let result = $state<Result | null>(null);
	let error = $state('');
	let busy = $state<'' | 'plan' | 'check'>('');
	let confirming = $state(false);

	const locale = $derived(i18n.locale === 'vi' ? 'vi-VN' : 'en-GB');
	const number = (n: number) => new Intl.NumberFormat(locale).format(n);
	const usd = (n: number) => new Intl.NumberFormat(locale, { minimumFractionDigits: 2, maximumFractionDigits: 4 }).format(n);
	const canRun = $derived(!!settings?.model && !!plan && plan.calls <= (settings?.calls_left ?? 0));

	$effect(() => {
		api<Settings>('/api/rules').then((s) => (settings = s), (e) => (error = (e as Error).message));
	});

	async function body() {
		return file ? { filename: file.name, content_base64: toBase64(await file.arrayBuffer()) } : { text };
	}

	async function estimate(event: SubmitEvent) {
		event.preventDefault();
		busy = 'plan';
		error = '';
		result = null;
		try {
			plan = await api<Plan>('/api/rules/plan', await body());
		} catch (e) {
			plan = null;
			error = (e as Error).message;
		}
		busy = '';
	}

	async function check() {
		busy = 'check';
		error = '';
		try {
			result = await api<Result>('/api/rules/check', { ...(await body()), confirm: true });
		} catch (e) {
			error = (e as Error).message;
		}
		settings = await api<Settings>('/api/rules').catch(() => settings);
		busy = '';
	}

	// Any change to the input makes the estimate stale; it must be made again before sending.
	function changed() {
		plan = null;
		result = null;
	}

	function sample() {
		text = SAMPLE;
		file = null;
		if (fileInput) fileInput.value = '';
		changed();
	}

	const law = (c: Cite) => `${unitLabel(c.unit_id.split('/').filter((p, i) => i === 0 || /^(article|clause|point)-/.test(p)).join('/'))} · ${c.document}`;
	const facts = $derived(result ? (['conflict', 'consistent', 'unclear', 'error'] as Verdict[]).filter((v) => result!.counts[v]) : []);
</script>

<svelte:head><title>{t('rules.title')} · Lexora</title></svelte:head>

<div class="page">
	<header class="page-head">
		<div>
			<h1 class="title">{t('rules.title')}</h1>
			<p class="lead muted">{t('rules.lead')}</p>
		</div>
	</header>

	<div class="layout">
		<div class="side">
			<form class="panel form" onsubmit={estimate}>
				<label class="field"><span>{t('rules.paste')}</span>
					<textarea rows="14" maxlength="60000" bind:value={text} oninput={changed} disabled={!!file}></textarea>
				</label>
				<label class="field"><span>{t('rules.file')}</span>
					<input type="file" accept={ACCEPT} bind:this={fileInput} onchange={(e) => { file = e.currentTarget.files?.[0] ?? null; changed(); }} />
					<span class="hint">{t('rules.file.hint')}</span>
				</label>
				<div class="row">
					<button class="btn primary" type="submit" disabled={!!busy || (!file && !text.trim())}>{t('rules.estimate')}</button>
					<button class="btn quiet" type="button" onclick={sample} disabled={!!busy}>{t('rules.sample')}</button>
				</div>
			</form>

			{#if plan}
				<section class="panel plan" aria-live="polite">
					<h2 class="heading">{t('rules.plan.title')}</h2>
					<p>{t('rules.plan.summary', { clauses: plan.clauses, calls: plan.calls, input: number(plan.input_tokens), output: number(plan.output_tokens) })}</p>
					{#if settings?.model}
						<p class="small muted">{t('rules.plan.model', { model: settings.model, left: settings.calls_left })}</p>
						<p class="small">{plan.cost_usd === null ? t('rules.plan.noCost') : t('rules.plan.cost', { cost: usd(plan.cost_usd) })}</p>
						{#if plan.calls > settings.calls_left}<p class="notice error small">{t('rules.plan.over')}</p>{/if}
					{:else if settings}
						<p class="notice small">{t('rules.off')}</p>
					{/if}
					<button class="btn primary" type="button" disabled={!canRun || !!busy} onclick={() => (confirming = true)}>
						<Icon name="send" />{t('rules.run')}
					</button>
				</section>
			{/if}
		</div>

		<section class="result" aria-live="polite" aria-busy={busy === 'check'}>
			{#if error}
				<p class="notice error" role="alert">{error}</p>
			{/if}
			{#if busy === 'check' && plan}
				<p class="muted">{t('rules.busy', { clauses: plan.clauses })}</p>
				<Skeleton lines={6} />
			{:else if result}
				<p class="facts">
					{#each facts as v (v)}<span class="fact {v}"><strong>{result.counts[v]}</strong> {t(`rules.facts.${v}` as MessageKey)}</span>{/each}
				</p>
				<ul class="list">
					{#each result.clauses as c (c.index)}
						<li class="panel item">
							<details open={c.verdict === 'conflict'}>
								<summary>
									<span class="chip {c.verdict}">{t(`rules.verdict.${c.verdict}` as MessageKey)}</span>
									<span class="name">{t('rules.clause', { n: c.index })}{#if c.heading}<span class="muted">{` · ${c.heading}`}</span>{/if}</span>
									<span class="open"><Icon name="chevron" size={16} /></span>
								</summary>
								<p class="line serif" lang="vi">“{c.text}”</p>
								{#if c.verdict === 'error'}
									<p class="small muted">{t('rules.error', { code: c.flags[0] ?? '' })}</p>
								{:else}
									{#if c.explanation}
										<p class="label">{t('rules.explanation')}</p>
										<p class="explanation" lang="vi">{c.explanation}</p>
									{/if}
									{#each c.flags as f (f)}<p class="small muted">{t(`rules.flag.${f}` as MessageKey)}</p>{/each}
									<p class="label">{t('rules.law')}</p>
									{#each c.citations as cite (cite.unit_id)}
										<details class="cite"><summary>{law(cite)}</summary><p class="quote serif" lang="vi">{cite.text}</p></details>
									{:else}
										<p class="small muted">{t('rules.noCitation')}</p>
									{/each}
								{/if}
							</details>
						</li>
					{/each}
				</ul>
				<p class="small muted spent">{t('rules.spent', { calls: result.calls, cost: usd(result.cost_usd) })}</p>
			{:else if !error}
				<p class="panel muted empty">{t('rules.empty')}</p>
			{/if}
			<p class="disclaimer small muted">{t('rules.disclaimer')}</p>
		</section>
	</div>
</div>

{#if plan && settings?.model}
	<ConfirmDialog bind:open={confirming} title={t('rules.confirmTitle')} confirmLabel={t('rules.go')} onconfirm={check}>
		<p>{t('rules.confirmBody', { clauses: plan.clauses, model: settings.model, calls: plan.calls })}</p>
		{#if plan.cost_usd !== null}<p>{t('rules.plan.cost', { cost: usd(plan.cost_usd) })}</p>{/if}
		<p class="small muted">{t('rules.confirmNote')}</p>
	</ConfirmDialog>
{/if}

<style>
	.lead {
		max-width: 72ch;
	}
	.layout {
		display: grid;
		grid-template-columns: minmax(0, 440px) minmax(0, 1fr);
		gap: 24px;
		align-items: start;
	}
	.side,
	.form {
		display: grid;
		gap: 16px;
	}
	textarea {
		font-size: 14px;
		line-height: 1.5;
	}
	.plan {
		display: grid;
		gap: 8px;
		justify-items: start;
	}
	.plan p,
	.plan .heading {
		margin: 0;
	}
	.plan .btn {
		margin-top: 4px;
	}
	.facts {
		display: flex;
		flex-wrap: wrap;
		gap: 6px 18px;
		margin: 0 0 16px;
	}
	.fact.conflict strong {
		color: var(--reject);
	}
	.list {
		display: grid;
		gap: 8px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.list .panel {
		padding: 14px 18px;
	}
	.item > details > summary {
		display: flex;
		align-items: center;
		gap: 10px;
		cursor: pointer;
		list-style: none;
	}
	.item > details > summary::-webkit-details-marker {
		display: none;
	}
	.open {
		display: inline-flex;
		margin-left: auto;
		color: var(--muted);
		transition: transform var(--dur-base) var(--ease-out);
	}
	.item > details[open] > summary .open {
		transform: rotate(180deg);
	}
	@media (prefers-reduced-motion: reduce) {
		.open {
			transition: none;
		}
	}
	.item summary .chip {
		flex: none;
		min-width: 128px;
		justify-content: center;
	}
	.chip.consistent {
		border-color: color-mix(in srgb, var(--approve) 45%, white);
		color: var(--approve);
	}
	.chip.unclear {
		border-color: color-mix(in srgb, var(--attention) 45%, white);
		color: var(--attention);
	}
	.chip.conflict,
	.chip.error {
		border-color: color-mix(in srgb, var(--reject) 45%, white);
		color: var(--reject);
	}
	.name {
		font-weight: 500;
	}
	.label {
		margin: 12px 0 4px;
	}
	.explanation {
		margin: 0;
		line-height: 1.55;
	}
	.line,
	.quote {
		margin: 10px 0 0;
		padding: 6px 12px;
		border-left: 2px solid var(--rule-strong);
		font-size: 15px;
		line-height: 1.5;
		white-space: pre-line;
	}
	.quote {
		margin-top: 4px;
		background: var(--desk);
	}
	.cite {
		margin-top: 6px;
	}
	.cite summary {
		width: fit-content;
		cursor: pointer;
		font-size: 13px;
		color: var(--ink-2);
	}
	.empty {
		margin: 0;
	}
	.spent,
	.disclaimer {
		margin: 16px 0 0;
	}
	@media (max-width: 900px) {
		.layout {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	@media (max-width: 600px) {
		.item summary .chip {
			min-width: 0;
		}
	}
</style>
