// ExpandableTable renders a standard Markdown table as a compact accordion preview
// showing the first `preview` rows with an inline "Show more" / "Show less" toggle.
export const ExpandableTable = ({ preview = 3, title, children }) => {
  const [expanded, setExpanded] = useState(false);
  const [totalRows, setTotalRows] = useState(0);
  const containerRef = useRef(null);

  // Normalize preview count to supported SSR CSS collapse cutoffs (3, 4, or 5).
  const safePreview = preview === 4 || preview === 5 ? preview : 3;

  // Measure the rendered Markdown table body rows after mount so the button shows exact counts.
  useEffect(() => {
    const root = containerRef.current;
    // Guard against unmounted refs during fast route transitions.
    if (!root) return;
    const rows = root.querySelectorAll("tbody tr");
    setTotalRows(rows.length);
  }, [children]);

  // Clamp hidden row count at zero when the table fits within the preview limit.
  const hiddenCount = totalRows > safePreview ? totalRows - safePreview : 0;
  // Keep the toggle visible before hydration or whenever extra rows exist beyond the preview cutoff.
  const canToggle = totalRows === 0 || hiddenCount > 0;
  // Show the exact remaining row count once measured; fall back to a generic label before mount.
  const expandLabel =
    hiddenCount > 0
      ? `Show more (${hiddenCount} more ${hiddenCount === 1 ? "row" : "rows"})`
      : "Show more";

  // Toggle between preview mode and the complete table.
  const toggleExpanded = () => setExpanded((prev) => !prev);

  return (
    <div
      ref={containerRef}
      className="fused-expandable-table"
      data-expanded={expanded ? "true" : "false"}
      data-preview={String(safePreview)}
    >
      {/* Render a card title header only when the caller supplies a section label. */}
      {title ? <div className="fused-expandable-table-header">{title}</div> : null}
      <div className="fused-expandable-table-body">
        {children}
        {/* Display the bottom gradient fade only while additional rows remain collapsed. */}
        {!expanded && canToggle ? (
          <div className="fused-expandable-table-fade" aria-hidden="true" />
        ) : null}
      </div>
      {/* Omit the toggle footer if the table already fits inside the preview window. */}
      {canToggle ? (
        <button
          type="button"
          className="fused-expandable-table-toggle"
          aria-expanded={expanded}
          onClick={toggleExpanded}
        >
          <span>{expanded ? "Show less" : expandLabel}</span>
          <svg
            className="fused-expandable-table-chevron"
            data-expanded={expanded ? "true" : "false"}
            width="14"
            height="14"
            viewBox="0 0 16 16"
            fill="none"
            aria-hidden="true"
          >
            <path
              d="M4 6l4 4 4-4"
              stroke="currentColor"
              strokeWidth="1.6"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
      ) : null}
    </div>
  );
};
