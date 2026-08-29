import { CATEGORY_META, CATEGORY_ORDER, type Category } from '../types'

interface Props {
  counts: Record<Category, number>
  active: Set<Category>
  onToggle: (category: Category) => void
  onReset: () => void
}

export function CategoryFilter({ counts, active, onToggle, onReset }: Props) {
  const allOn = active.size === 0

  return (
    <div className="filter">
      <button
        type="button"
        className={`chip${allOn ? ' chip--on' : ''}`}
        onClick={onReset}
        aria-pressed={allOn}
      >
        전체
      </button>
      {CATEGORY_ORDER.map((category) => {
        const meta = CATEGORY_META[category]
        const on = active.has(category)
        return (
          <button
            key={category}
            type="button"
            className={`chip${on ? ' chip--on' : ''}`}
            style={on ? { borderColor: meta.color, color: meta.color } : undefined}
            onClick={() => onToggle(category)}
            aria-pressed={on}
          >
            <span aria-hidden="true">{meta.emoji}</span> {meta.label}
            <span className="chip__count">{counts[category]}</span>
          </button>
        )
      })}
    </div>
  )
}
