<script lang="ts">
	import { tick } from 'svelte';
	import Tabs from '#lib/components/Tabs.svelte';
	import { reducedMotion } from '#lib/motion.js';
	import { api } from '#lib/api.js';
	import { i18n, t, unitLabel } from '#lib/i18n/index.svelte.js';
	import type { MessageKey } from '#lib/i18n/vi.js';

	type Kind = 'severance' | 'overtime' | 'leave' | 'probation';
	type Step = { key: string; values: Record<string, number | boolean>; cites: string[] };
	type Cite = { unit_id: string; document: string; quote: string };
	type Result = { kind: string; amount: number; eligible?: boolean; steps: Step[]; notes: Step[]; cites: Record<string, Cite> };

	const MONEY = new Set(['salary', 'amount', 'pay', 'hourly_wage', 'minimum', 'offered', 'shortfall']);
	const PERCENT = new Set(['rate', 'night_rate', 'base']);

	let kind = $state<Kind>('severance');
	let result = $state<Result | null>(null);
	let error = $state('');
	let busy = $state(false);
	let resultEl = $state<HTMLElement | null>(null);

	// Defaults are a plausible case, so the first Calculate already shows a full worked example.
	let severanceKind = $state<'severance' | 'job_loss'>('severance');
	let monthsWorked = $state(40);
	let monthsInsured = $state(0);
	let monthsPaid = $state(0);
	let salaryAvg = $state(10_000_000);
	let hourlyWage = $state(50_000);
	let dayType = $state<'weekday' | 'weekly_off' | 'holiday'>('weekday');
	let dayHours = $state(2);
	let nightHours = $state(0);
	let category = $state<'normal' | 'heavy' | 'very_heavy'>('normal');
	let years = $state(0);
	let monthsThisYear = $state(12);
	let salaryJob = $state(10_000_000);
	let offered = $state<number | null>(null);

	const locale = $derived(i18n.locale === 'vi' ? 'vi-VN' : 'en-GB');
	const money = (n: number) => new Intl.NumberFormat(locale, { style: 'currency', currency: 'VND' }).format(n);
	const number = (n: number) => new Intl.NumberFormat(locale, { maximumFractionDigits: 2 }).format(n);
	const percent = (n: number) => new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 0 }).format(n);

	function line(step: Step, group: 'step' | 'note'): string {
		const flag = Object.values(step.values).find((v) => typeof v === 'boolean');
		const key = `calc.${group}.${step.key}${flag === undefined ? '' : flag ? '.yes' : '.no'}` as MessageKey;
		const params: Record<string, string> = {};
		for (const [name, value] of Object.entries(step.values)) {
			if (typeof value === 'boolean') continue;
			params[name] = MONEY.has(name) ? money(value) : PERCENT.has(name) ? percent(value) : number(value);
		}
		return t(key, params);
	}

	// "Điều 46, khoản 1", without the chapter and section the article is filed under.
	const article = (unitId: string) => unitLabel(unitId.split('/').filter((part, i) => i === 0 || /^(article|clause|point)-/.test(part)).join('/'));

	const tabs = $derived([
		{ id: 'severance' as const, label: t('calc.tab.severance') },
		{ id: 'overtime' as const, label: t('calc.tab.overtime') },
		{ id: 'leave' as const, label: t('calc.tab.leave') },
		{ id: 'probation' as const, label: t('calc.tab.probation') }
	]);

	function request(): [string, Record<string, unknown>] {
		if (kind === 'severance')
			return ['severance', { kind: severanceKind, months_worked: monthsWorked, months_insured: monthsInsured, months_paid: monthsPaid, salary: salaryAvg }];
		if (kind === 'overtime') return ['overtime', { hourly_wage: hourlyWage, day_type: dayType, day_hours: dayHours, night_hours: nightHours }];
		if (kind === 'leave') return ['leave', { category, years_of_service: years, months_this_year: monthsThisYear }];
		return ['probation', { salary: salaryJob, offered: offered ?? null }];
	}

	async function run(event: SubmitEvent) {
		event.preventDefault();
		busy = true;
		error = '';
		const [path, body] = request();
		try {
			result = await api<Result>(`/api/calc/${path}`, body);
		} catch (e) {
			result = null;
			error = (e as Error).message;
		}
		busy = false;
		// On a phone the result sits below the form: bring it into view.
		await tick();
		if (resultEl && resultEl.getBoundingClientRect().top > innerHeight - 80) resultEl.scrollIntoView({ block: 'start', behavior: reducedMotion() ? 'auto' : 'smooth' });
	}

	// A result belongs to the tab it was computed on.
	function switchTab() {
		result = null;
		error = '';
	}
</script>

<svelte:head><title>{t('calc.title')} · Lexora</title></svelte:head>

<div class="page">
	<header class="page-head">
		<div>
			<h1 class="title">{t('calc.title')}</h1>
			<p class="lead muted">{t('calc.lead')}</p>
		</div>
	</header>

	<Tabs {tabs} bind:value={kind} label={t('calc.tabs')} idPrefix="calc" controls="calc-panel" onchange={switchTab} />

	<div class="layout" id="calc-panel" role="tabpanel" aria-labelledby="calc-{kind}">
		<form class="panel form" onsubmit={run}>
			{#if kind === 'severance'}
				<fieldset class="choices">
					<legend>{t('calc.kind')}</legend>
					{#each ['severance', 'job_loss'] as const as k (k)}
						<label class="choice"><input type="radio" name="severance-kind" value={k} bind:group={severanceKind} /><strong>{t(`calc.kind.${k}`)}</strong><span>{t(`calc.kind.${k}.help`)}</span></label>
					{/each}
				</fieldset>
				<label class="field"><span>{t('calc.monthsWorked')}</span><input type="number" inputmode="numeric" min="0" max="1200" step="1" required bind:value={monthsWorked} /><span class="hint">{t('calc.monthsWorked.hint')}</span></label>
				<label class="field"><span>{t('calc.monthsInsured')}</span><input type="number" inputmode="numeric" min="0" max="1200" step="1" required bind:value={monthsInsured} /></label>
				<label class="field"><span>{t('calc.monthsPaid')}</span><input type="number" inputmode="numeric" min="0" max="1200" step="1" required bind:value={monthsPaid} /></label>
				<label class="field"><span>{t('calc.salaryAvg')}</span><input type="number" inputmode="numeric" min="0" step="1" required bind:value={salaryAvg} /><span class="hint figure">{money(salaryAvg || 0)}</span></label>
			{:else if kind === 'overtime'}
				<label class="field"><span>{t('calc.hourlyWage')}</span><input type="number" inputmode="numeric" min="0" step="1" required bind:value={hourlyWage} /><span class="hint figure">{money(hourlyWage || 0)}</span></label>
				<fieldset class="choices">
					<legend>{t('calc.dayType')}</legend>
					{#each ['weekday', 'weekly_off', 'holiday'] as const as d (d)}
						<label class="choice"><input type="radio" name="day-type" value={d} bind:group={dayType} /><strong>{t(`calc.dayType.${d}`)}</strong></label>
					{/each}
				</fieldset>
				<div class="pair">
					<label class="field"><span>{t('calc.dayHours')}</span><input type="number" inputmode="decimal" min="0" max="24" step="0.5" required bind:value={dayHours} /></label>
					<label class="field"><span>{t('calc.nightHours')}</span><input type="number" inputmode="decimal" min="0" max="24" step="0.5" required bind:value={nightHours} /><span class="hint">{t('calc.nightHours.hint')}</span></label>
				</div>
			{:else if kind === 'leave'}
				<fieldset class="choices">
					<legend>{t('calc.category')}</legend>
					<label class="choice"><input type="radio" name="category" value="normal" bind:group={category} /><strong>{t('calc.category.normal')}</strong></label>
					<label class="choice"><input type="radio" name="category" value="heavy" bind:group={category} /><strong>{t('calc.category.heavy')}</strong><span>{t('calc.category.heavy.help')}</span></label>
					<label class="choice"><input type="radio" name="category" value="very_heavy" bind:group={category} /><strong>{t('calc.category.very_heavy')}</strong></label>
				</fieldset>
				<label class="field"><span>{t('calc.years')}</span><input type="number" inputmode="numeric" min="0" max="100" step="1" required bind:value={years} /></label>
				<label class="field"><span>{t('calc.monthsThisYear')}</span><input type="number" inputmode="numeric" min="1" max="12" step="1" required bind:value={monthsThisYear} /></label>
			{:else}
				<label class="field"><span>{t('calc.salaryJob')}</span><input type="number" inputmode="numeric" min="0" step="1" required bind:value={salaryJob} /><span class="hint figure">{money(salaryJob || 0)}</span></label>
				<label class="field"><span>{t('calc.offered')}</span><input type="number" inputmode="numeric" min="0" step="1" bind:value={offered} /><span class="hint">{offered ? money(offered) : t('calc.offered.hint')}</span></label>
			{/if}
			<button class="btn primary" type="submit" disabled={busy}>{t('calc.run')}</button>
		</form>

		<section class="panel result" aria-live="polite" bind:this={resultEl}>
			{#if error}
				<p class="notice error" role="alert">{error}</p>
			{:else if result}
				<p class="label">{result.kind === 'annual_leave' ? t('calc.result.days') : t('calc.result.money')}</p>
				<p class="amount figure">
					{#if result.eligible === false}{t('calc.result.none')}{:else if result.kind === 'annual_leave'}{t('calc.days', { n: number(result.amount) })}{:else}{money(result.amount)}{/if}
				</p>
				{#if result.steps.length}
					<h2 class="heading">{t('calc.steps')}</h2>
					<ol class="steps">
						{#each result.steps as step, i (i)}
							<li>
								<p>{line(step, 'step')}</p>
								{@render cites(step.cites)}
							</li>
						{/each}
					</ol>
				{/if}
				{#if result.notes.length}
					<h2 class="heading">{t('calc.notes')}</h2>
					<ul class="steps notes">
						{#each result.notes as note (note.key)}
							<li><p>{line(note, 'note')}</p>{@render cites(note.cites)}</li>
						{/each}
					</ul>
				{/if}
			{:else}
				<p class="muted empty">{t('calc.empty')}</p>
			{/if}
			<p class="disclaimer small muted">{t('calc.disclaimer')}</p>
		</section>
	</div>
</div>

{#snippet cites(ids: string[])}
	{#each ids as id (id)}
		{@const c = result?.cites[id]}
		{#if c}
			<details class="cite">
				<summary>{article(c.unit_id)} · {t(`calc.doc.${c.unit_id.split('/')[0]}` as MessageKey)}</summary>
				<p class="quote serif" lang="vi">“{c.quote}”</p>
			</details>
		{/if}
	{/each}
{/snippet}

<style>
	.lead {
		max-width: 64ch;
	}
	.layout {
		display: grid;
		grid-template-columns: minmax(0, 400px) minmax(0, 1fr);
		gap: 24px;
		align-items: start;
		margin-top: 24px;
	}
	.form {
		display: grid;
		gap: 16px;
	}
	.form .btn {
		justify-self: start;
	}
	.choices {
		display: grid;
		gap: 8px;
		margin: 0;
		padding: 0;
		border: 0;
	}
	.choices legend {
		margin-bottom: 2px;
		padding: 0;
		font-size: 14px;
		font-weight: 500;
	}
	.pair {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 12px;
		align-items: start;
	}
	.figure {
		font-variant-numeric: tabular-nums;
	}
	.amount {
		margin: 4px 0 20px;
		font-size: 32px;
		font-weight: 600;
		line-height: 1.2;
		color: var(--ink);
	}
	.steps {
		display: grid;
		gap: 14px;
		margin: 8px 0 20px;
		padding-left: 20px;
	}
	.notes {
		list-style: disc;
	}
	.steps p {
		margin: 0;
	}
	.cite {
		margin-top: 6px;
	}
	.cite summary {
		width: fit-content;
		font-size: 13px;
		color: var(--ink-2);
		cursor: pointer;
	}
	.cite summary:hover {
		color: var(--ink);
	}
	.quote {
		margin: 6px 0 0;
		padding: 8px 12px;
		border-left: 2px solid var(--rule-strong);
		background: var(--desk);
		font-size: 15px;
		line-height: 1.55;
	}
	.empty {
		margin: 0;
	}
	.disclaimer {
		margin: 20px 0 0;
		padding-top: 16px;
		border-top: 1px solid var(--rule);
	}
	@media (max-width: 860px) {
		.layout {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>
