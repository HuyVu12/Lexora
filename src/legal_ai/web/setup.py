"""Standard-library pieces of the web app: command-line options, opt-in 9Router providers and
the background extraction job. Kept free of FastAPI so they import without the `web` extra.
"""

from pathlib import Path

# The frozen research scope v3 (configs/experiment-scope-v3.json) and its amendment edges (configs/experiments/validity).
DEFAULT_STATUTES = "data/normalized/experiment-scope-v3-v48feefc6d53b"
DEFAULT_AMENDMENTS = "data/kb/amendments-scope-v3-v48feefc6d53b-v2"


def add_arguments(parser, default_port):
    parser.add_argument("--store", default="data/kb/import-demo.sqlite")
    parser.add_argument("--seed", help="Existing evidence-graph-v2 graph.json; used only for a new store")
    parser.add_argument("--port", type=int, default=default_port)
    parser.add_argument("--source-catalog", help="Local pinned source-library-v1 catalog; no network access")
    parser.add_argument("--router-model", help="Opt in to one explicitly approved 9Router model for cited answers")
    parser.add_argument("--router-max-calls", type=int, default=3)
    parser.add_argument("--extract-model", help="Opt in to one approved 9Router model for norm extraction of public KBs")
    parser.add_argument("--extract-max-calls", type=int, default=60)
    parser.add_argument("--extract-timeout", type=int, default=90, help="Seconds per extraction request")
    parser.add_argument("--embedding-model", help="Opt in to one approved 9Router embedding model for public KBs")
    parser.add_argument("--embedding-dimensions", type=int, default=768)
    parser.add_argument("--embedding-max-calls", type=int, default=200)
    parser.add_argument("--embedding-endpoint", choices=["9router", "lightning"], default="9router",
                        help="9router: the router named in .env with --embedding-model; lightning: local BAAI/bge-m3 on a Lightning Studio "
                             "behind an SSH tunnel (LIGHTNING_EMBED_URL and LIGHTNING_EMBED_KEY in .env)")
    parser.add_argument("--approve-lightning", action="store_true", help="Explicitly authorize semantic search through the Lightning embedding service")
    parser.add_argument("--approve-router", action="store_true", help="Explicitly authorize the exact selected routes; does not assert pricing")
    parser.add_argument("--extract-claude-model", help="Norm extraction of public KBs through the local claude CLI instead of 9Router, e.g. claude-opus-5-5")
    parser.add_argument("--extract-claude-effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    parser.add_argument("--extract-claude-max-calls", type=int, default=40, help="Call budget of this run for Claude Code extraction")
    parser.add_argument("--catalog", help="Offline document catalog (catalog-v1 SQLite); default data/catalog/catalog-v1.sqlite when present")
    parser.add_argument("--statutes", help=f"Frozen contract bundle for the date lookup; default {DEFAULT_STATUTES} when present")
    parser.add_argument("--amendments", help=f"amendment-rules-v2 edges directory for the date lookup; default {DEFAULT_AMENDMENTS} when present")
    parser.add_argument("--allow-vbpl", action="store_true", help="Let reviewers fetch one vbpl.vn document per confirmed request")
    parser.add_argument("--vbpl-dir", default="data/raw/vbpl", help="Snapshot directory for fetched vbpl.vn documents")
    parser.add_argument("--proposal-model", help="Model for question proposals and drafts through the local claude CLI, e.g. claude-opus-5-5")
    parser.add_argument("--proposal-effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    parser.add_argument("--proposal-max-calls", type=int, default=40, help="Call budget of this run for proposals and drafts")
    parser.add_argument("--rules-model", help="Model for checking house rules against the statutes through the local claude CLI, e.g. claude-opus-5-5")
    parser.add_argument("--rules-effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    parser.add_argument("--rules-max-calls", type=int, default=20, help="Call budget of this run for house-rules checks (5 clauses per call)")
    parser.add_argument("--approve-claude", action="store_true", help="Explicitly authorize model calls through Claude Code for this run")


def providers(args, parser):
    """Build the opt-in (provider, extractor, embedder); each stays None unless its flag is given."""
    provider = extractor = embedder = None
    # Flag conflicts first, so a wrong combination is reported as such even on a machine without Lexora's .env.
    if args.extract_claude_model and args.extract_model:
        parser.error("choose one extractor: --extract-model (9Router) or --extract-claude-model (Claude Code)")
    if args.embedding_endpoint == "lightning" and args.embedding_model:
        parser.error("--embedding-model belongs to the 9router endpoint; the lightning endpoint always serves " + LIGHTNING_MODEL)
    if args.router_model or args.extract_model or args.embedding_model:
        from legal_ai.providers.router import RouterEmbeddings, RouterProvider, read_settings
        settings = read_settings(Path.cwd() / ".env")

        def model(name):
            # Accept a MODEL_* alias from Lexora's .env, e.g. MODEL_OSS_120B.
            return settings[name] if name.startswith("MODEL_") and settings.get(name) else name

        if args.router_model:
            provider = RouterProvider(settings, model=model(args.router_model), approved_route=args.approve_router, max_calls=args.router_max_calls)
        if args.extract_model:
            extractor = RouterProvider(settings, model=model(args.extract_model), approved_route=args.approve_router,
                                       max_calls=args.extract_max_calls, timeout=args.extract_timeout)
        if args.embedding_model:
            embedder = RouterEmbeddings(settings, model=model(args.embedding_model), approved_route=args.approve_router,
                                        max_calls=args.embedding_max_calls, dimensions=args.embedding_dimensions)
    elif args.approve_router:
        parser.error("--approve-router requires --router-model, --extract-model or --embedding-model")
    if args.embedding_endpoint == "lightning":
        embedder = lightning_embedder(args, parser)
    elif args.approve_lightning:
        parser.error("--approve-lightning requires --embedding-endpoint lightning")
    if args.extract_claude_model:
        if not args.approve_claude:
            parser.error("--extract-claude-model requires --approve-claude")
        from legal_ai.providers.claude_code import ClaudeCodeProvider
        extractor = ClaudeCodeProvider(model=args.extract_claude_model, effort=args.extract_claude_effort,
                                       max_calls=args.extract_claude_max_calls, approved=True)
    return provider, extractor, embedder


LIGHTNING_MODEL = "BAAI/bge-m3"
LIGHTNING_DIMENSIONS = 1024


def lightning_embedder(args, parser):
    """RouterEmbeddings aimed at the Lightning Studio service (loopback tunnel); URL and key come from Lexora's .env only."""
    if args.embedding_model:
        parser.error("--embedding-model belongs to the 9router endpoint; the lightning endpoint always serves " + LIGHTNING_MODEL)
    if not args.approve_lightning:
        parser.error("--embedding-endpoint lightning requires --approve-lightning")
    from legal_ai.providers.router import RouterEmbeddings, read_settings
    env = read_settings(Path.cwd() / ".env")
    if not env.get("LIGHTNING_EMBED_URL") or not env.get("LIGHTNING_EMBED_KEY"):
        parser.error("--embedding-endpoint lightning needs LIGHTNING_EMBED_URL and LIGHTNING_EMBED_KEY in Lexora's .env")
    class LightningEmbeddings(RouterEmbeddings):
        MAX_BATCH = 16  # 64 long passages took over 60 s on the 4-core CPU Studio (25/11/2026); 16 take a few seconds

    try:
        return LightningEmbeddings({"9ROUTER_URL": env["LIGHTNING_EMBED_URL"], "9ROUTER_KEY": env["LIGHTNING_EMBED_KEY"]},
                                model=LIGHTNING_MODEL, approved_route=True, max_calls=args.embedding_max_calls,
                                dimensions=LIGHTNING_DIMENSIONS, timeout=60)
    except ValueError as exc:
        parser.error(f"LIGHTNING_EMBED_URL is not accepted: {exc}")


def run_extraction(store, extractor, draft_id, units, targets):
    """Background AI extraction for one draft. Never raises; the draft records the outcome."""
    from legal_ai.extraction.llm_norms import extract
    try:
        claims, evidence, reports, errors = extract(units, targets, extractor,
                                                    progress=lambda done, total: store.extraction_progress(draft_id, done, total))
        store.finish_extraction(draft_id, claims, evidence, reports, errors)
    except Exception:  # Keep the server alive and unblock review with rule results.
        store.fail_extraction(draft_id, "internal_error")


def sources(args):
    """(catalog_path, vbpl_dir) for create_app: the catalog when given or present by default; vbpl only when allowed."""
    default = Path("data/catalog/catalog-v1.sqlite")
    catalog = args.catalog or (str(default) if default.is_file() else None)
    return catalog, (args.vbpl_dir if args.allow_vbpl else None)


def statutes(args):
    """The StatuteLookup for the date lookup page, or None when no bundle is given or present by default."""
    bundle = args.statutes or (DEFAULT_STATUTES if Path(DEFAULT_STATUTES, "units.jsonl").is_file() else None)
    if not bundle:
        return None
    edges = args.amendments or (DEFAULT_AMENDMENTS if Path(DEFAULT_AMENDMENTS, "edges.jsonl").is_file() else None)
    from legal_ai.kb.lookup import StatuteLookup
    return StatuteLookup(bundle, edges)


def proposer(args, parser):
    """The Claude Code provider for question proposals, or None; it needs both --proposal-model and --approve-claude."""
    if not args.proposal_model:
        if args.approve_claude and not args.extract_claude_model and not args.rules_model:
            parser.error("--approve-claude requires --proposal-model, --extract-claude-model or --rules-model")
        return None
    if not args.approve_claude:
        parser.error("--proposal-model requires --approve-claude")
    from legal_ai.providers.claude_code import ClaudeCodeProvider
    return ClaudeCodeProvider(model=args.proposal_model, effort=args.proposal_effort, max_calls=args.proposal_max_calls, approved=True)


def rules_checker(args, parser):
    """The Claude Code provider for house-rules checks, or None; it needs both --rules-model and --approve-claude."""
    if not args.rules_model:
        return None
    if not args.approve_claude:
        parser.error("--rules-model requires --approve-claude")
    from legal_ai.providers.claude_code import ClaudeCodeProvider
    return ClaudeCodeProvider(model=args.rules_model, effort=args.rules_effort, max_calls=args.rules_max_calls, approved=True)
