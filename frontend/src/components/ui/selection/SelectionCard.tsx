import { cn } from "@/lib/utils"
import { Checkbox } from "@/components/ui/checkbox"
import { CollapsibleSection } from "@/components/ui/collapsible"
import type { CollapsibleField } from "./types"

export interface SelectionCardProps {
  id: string
  title: string
  description?: string
  selected: boolean
  onSelectedChange: (selected: boolean) => void
  collapsibleFields?: CollapsibleField[]
  className?: string
}

export function SelectionCard({
  id,
  title,
  description,
  selected,
  onSelectedChange,
  collapsibleFields = [],
  className,
}: SelectionCardProps) {
  return (
    <div
      className={cn(
        "rounded-lg border border-border/50 bg-card text-card-foreground shadow-sm transition-colors hover:bg-accent/50",
        selected && "border-primary/70 bg-primary/5",
        className
      )}
    >
      <div className="p-4">
        <div className="flex items-start gap-3">
          <Checkbox
            id={id}
            checked={selected}
            onCheckedChange={(checked) =>
              onSelectedChange(checked as boolean)
            }
            className="mt-1"
          />
          <div className="flex-1 space-y-1">
            <div>
              <label
                htmlFor={id}
                className="text-sm font-medium leading-none cursor-pointer"
              >
                {title}
              </label>
              {description && (
                <p className="text-sm text-muted-foreground mt-2 mb-2">
                  {description}
                </p>
              )}
            </div>

            {collapsibleFields.length > 0 && (
              <div className="space-y-1">
                {collapsibleFields.map((field) => (
                  <CollapsibleSection
                    key={field.key}
                    title={field.label}
                    defaultOpen={field.defaultOpen ?? false}
                    className="px-0! py-0! justify-start! hover:bg-transparent"
                    showIcon={true}
                  >
                    <div className="text-sm pt-1 pb-2">
                      {field.content}
                    </div>
                  </CollapsibleSection>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
