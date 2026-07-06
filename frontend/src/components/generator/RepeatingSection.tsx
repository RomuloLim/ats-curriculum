export type FieldType = "text" | "textarea" | "bullets" | "taglist";

export interface FieldConfig<T> {
  key: keyof T;
  label: string;
  type: FieldType;
  placeholder?: string;
}

interface Props<T> {
  title: string;
  addLabel: string;
  items: T[];
  setItems: (items: T[]) => void;
  fields: FieldConfig<T>[];
  emptyItem: () => T;
  itemLabel: (item: T, index: number) => string;
}

function fieldValueToText(value: unknown, type: FieldType): string {
  if (type === "bullets" || type === "taglist") {
    return Array.isArray(value) ? value.join(type === "bullets" ? "\n" : ", ") : "";
  }
  return typeof value === "string" ? value : "";
}

function textToFieldValue(text: string, type: FieldType): unknown {
  if (type === "bullets") {
    return text.split("\n").map((line) => line.trim()).filter(Boolean);
  }
  if (type === "taglist") {
    return text.split(",").map((tag) => tag.trim()).filter(Boolean);
  }
  return text;
}

export function RepeatingSection<T extends object>({
  title,
  addLabel,
  items,
  setItems,
  fields,
  emptyItem,
  itemLabel,
}: Props<T>) {
  const updateField = (index: number, key: keyof T, type: FieldType, text: string) => {
    const next = items.slice();
    next[index] = { ...next[index], [key]: textToFieldValue(text, type) };
    setItems(next);
  };

  const removeItem = (index: number) => {
    setItems(items.filter((_, i) => i !== index));
  };

  const moveItem = (index: number, direction: -1 | 1) => {
    const target = index + direction;
    if (target < 0 || target >= items.length) return;
    const next = items.slice();
    [next[index], next[target]] = [next[target], next[index]];
    setItems(next);
  };

  return (
    <section className="form-section">
      <h2>{title}</h2>
      {items.map((item, index) => (
        <div className="repeating-item" key={index}>
          <div className="repeating-item-header">
            <strong>{itemLabel(item, index) || `Item ${index + 1}`}</strong>
            <div className="repeating-item-actions">
              <button type="button" onClick={() => moveItem(index, -1)} disabled={index === 0}>
                ↑
              </button>
              <button type="button" onClick={() => moveItem(index, 1)} disabled={index === items.length - 1}>
                ↓
              </button>
              <button type="button" onClick={() => removeItem(index)} className="danger">
                Remove
              </button>
            </div>
          </div>
          {fields.map((field) => (
            <label key={String(field.key)} className="field">
              <span>{field.label}</span>
              {field.type === "textarea" || field.type === "bullets" ? (
                <textarea
                  rows={field.type === "bullets" ? 4 : 2}
                  placeholder={field.placeholder}
                  value={fieldValueToText(item[field.key], field.type)}
                  onChange={(e) => updateField(index, field.key, field.type, e.target.value)}
                />
              ) : (
                <input
                  type="text"
                  placeholder={field.placeholder}
                  value={fieldValueToText(item[field.key], field.type)}
                  onChange={(e) => updateField(index, field.key, field.type, e.target.value)}
                />
              )}
            </label>
          ))}
        </div>
      ))}
      <button type="button" className="add-button" onClick={() => setItems([...items, emptyItem()])}>
        + Add {addLabel}
      </button>
    </section>
  );
}
