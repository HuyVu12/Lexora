<script lang="ts">
	import Icon from '#lib/components/Icon.svelte';
	import { api } from '#lib/api.js';
	import { ACCEPT, toBase64 } from '#lib/files.js';
	import { t, unitLabel } from '#lib/i18n/index.svelte.js';
	import type { MessageKey } from '#lib/i18n/vi.js';

	type Quote = { text: string; start: number; end: number };
	type Cite = { unit_id: string; document: string; quote: string };
	type Item = { key: string; found: boolean; partial: boolean; evidence: Quote[]; cite: Cite };
	type Warning = { key: string; value: number; evidence: Quote; cite: Cite };
	type Result = { items: Item[]; warnings: Warning[]; found: number; total: number };

	// A made-up contract for trying the check; it deliberately misses three contents and breaks two probation rules.
	const SAMPLE = `HỢP ĐỒNG LAO ĐỘNG (MẪU MINH HỌA, KHÔNG PHẢI HỢP ĐỒNG THẬT)
Bên A (người sử dụng lao động): Công ty TNHH Ví Dụ, trụ sở: 1 Đường Giả Định, Hà Nội
Đại diện: Ông Nguyễn Văn A, chức vụ: Giám đốc
Bên B (người lao động): Trần Thị B, sinh ngày 01/01/1995, giới tính: Nữ
Nơi cư trú: 2 Phố Mẫu, Hà Nội; số CCCD: 000000000000
Công việc: kế toán viên; địa điểm làm việc: trụ sở Bên A
Loại hợp đồng: xác định thời hạn 24 tháng
Mức lương: 12.000.000 đồng/tháng; hình thức trả lương: chuyển khoản; trả vào ngày 05 hằng tháng
Phụ cấp ăn trưa 730.000 đồng/tháng
Thời giờ làm việc 8 giờ/ngày; nghỉ hằng tuần vào Chủ nhật
Bảo hiểm xã hội, bảo hiểm y tế, bảo hiểm thất nghiệp theo quy định
Thời gian thử việc 3 tháng, lương thử việc bằng 70% mức lương`;

	let text = $state('');
	let file = $state<File | null>(null);
	let fileInput = $state<HTMLInputElement | null>(null);
	let result = $state<Result | null>(null);
	let error = $state('');
	let busy = $state(false);

	async function run(event: SubmitEvent) {
		event.preventDefault();
		busy = true;
		error = '';
		try {
			const body = file ? { filename: file.name, content_base64: toBase64(await file.arrayBuffer()) } : { text };
			result = await api<Result>('/api/contract/check', body);
		} catch (e) {
			result = null;
			error = (e as Error).message;
		}
		busy = false;
	}

	function sample() {
		text = SAMPLE;
		file = null;
		if (fileInput) fileInput.value = '';
	}

	const standing = (item: Item) => (item.found ? 'found' : item.partial ? 'partial' : 'missing');
	const law = (c: Cite) => `${unitLabel(c.unit_id.split('/').filter((p, i) => i === 0 || /^(article|clause|point)-/.test(p)).join('/'))} · ${t('calc.doc.45-2019-qh14')}`;
</script>

<svelte:head><title>{t('contract.title')} · Lexora</title></svelte:head>

<div class="page">
	<header class="page-head">
		<div>
			<h1 class="title">{t('contract.title')}</h1>
			<p class="lead muted">{t('contract.lead')}</p>
		</div>
	</header>

	<div class="layout">
		<form class="panel form" onsubmit={run}>
			<label class="field"><span>{t('contract.paste')}</span><textarea rows="14" maxlength="200000" bind:value={text} disabled={!!file}></textarea></label>
			<label class="field"><span>{t('contract.file')}</span>
				<input type="file" accept={ACCEPT} bind:this={fileInput} onchange={(e) => (file = e.currentTarget.files?.[0] ?? null)} />
				<span class="hint">{t('contract.file.hint')}</span>
			</label>
			<div class="row">
				<button class="btn primary" type="submit" disabled={busy || (!file && !text.trim())}>{t('contract.run')}</button>
				<button class="btn quiet" type="button" onclick={sample}>{t('contract.sample')}</button>
			</div>
		</form>

		<section class="result" aria-live="polite">
			{#if error}
				<p class="notice error" role="alert">{error}</p>
			{:else if result}
				<p class="facts">
					<span><strong>{result.found}/{result.total}</strong> {t('contract.facts.found')}</span>
					{#if result.warnings.length}<span><strong>{result.warnings.length}</strong> {t('contract.facts.warnings')}</span>{/if}
				</p>
				{#if result.warnings.length}
					<h2 class="heading">{t('contract.warnings')}</h2>
					<ul class="list">
						{#each result.warnings as w, i (i)}
							<li class="panel warning">
								<p class="what">{t(`contract.warning.${w.key}` as MessageKey, { value: w.value })}</p>
								<p class="line serif" lang="vi">“{w.evidence.text.trim()}”</p>
								<details class="cite"><summary>{law(w.cite)}</summary><p class="quote serif" lang="vi">“{w.cite.quote}”</p></details>
							</li>
						{/each}
					</ul>
				{/if}
				<h2 class="heading">{t('contract.items')}</h2>
				<ul class="list">
					{#each result.items as item (item.key)}
						<li class="panel item">
							<details>
								<summary>
									<span class="chip {standing(item)}">{t(`contract.state.${standing(item)}` as MessageKey)}</span>
									<span class="name">{item.key}) {t(`contract.item.${item.key}` as MessageKey)}</span>
									<span class="open"><Icon name="chevron" size={16} /></span>
								</summary>
								{#if item.evidence.length}
									<p class="label">{t('contract.evidence')}</p>
									{#each item.evidence as q (q.start)}<p class="line serif" lang="vi">“{q.text.trim()}”</p>{/each}
								{/if}
								<p class="label">{t('contract.law')} · {law(item.cite)}</p>
								<p class="quote serif" lang="vi">“{item.cite.quote}”</p>
							</details>
						</li>
					{/each}
				</ul>
			{:else}
				<p class="panel muted empty">{t('contract.empty')}</p>
			{/if}
			<p class="disclaimer small muted">{t('contract.disclaimer')}</p>
		</section>
	</div>
</div>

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
	.form {
		display: grid;
		gap: 16px;
	}
	textarea {
		font-size: 14px;
		line-height: 1.5;
	}
	.result > .facts {
		margin: 0 0 16px;
	}
	.heading {
		margin: 20px 0 8px;
	}
	.result > .heading:first-of-type {
		margin-top: 0;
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
	.warning {
		border-color: #f0d3a1;
		background: var(--attention-soft);
	}
	.what {
		margin: 0;
		font-weight: 500;
	}
	.item summary {
		display: flex;
		align-items: center;
		gap: 10px;
		cursor: pointer;
		list-style: none;
	}
	.item summary::-webkit-details-marker {
		display: none;
	}
	.open {
		display: inline-flex;
		margin-left: auto;
		color: var(--muted);
		transition: transform var(--dur-base) var(--ease-out);
	}
	details[open] > summary .open {
		transform: rotate(180deg);
	}
	@media (prefers-reduced-motion: reduce) {
		.open {
			transition: none;
		}
	}
	.item summary .chip {
		flex: none;
		min-width: 104px;
		justify-content: center;
	}
	.chip.found {
		border-color: color-mix(in srgb, var(--approve) 45%, white);
		color: var(--approve);
	}
	.chip.partial {
		border-color: color-mix(in srgb, var(--attention) 45%, white);
		color: var(--attention);
	}
	.chip.missing {
		border-color: color-mix(in srgb, var(--reject) 45%, white);
		color: var(--reject);
	}
	.name {
		font-weight: 500;
	}
	.label {
		margin: 12px 0 4px;
	}
	.line,
	.quote {
		margin: 4px 0 0;
		padding: 6px 12px;
		border-left: 2px solid var(--rule-strong);
		font-size: 15px;
		line-height: 1.5;
	}
	.quote {
		background: var(--desk);
	}
	.warning .line {
		border-left-color: var(--attention);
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
	.disclaimer {
		margin: 20px 0 0;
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
