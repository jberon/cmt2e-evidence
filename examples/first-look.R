# A first look at the CMT2E evidence dataset, in R. There is nothing to install: it uses only what comes with R.
#
#   Rscript first-look.R            reads the tables from the web
#   Rscript first-look.R ../data    reads them from a folder
#
# first-look.py does the same in Python and gives the same numbers.

options(width = 200)
from <- commandArgs(trailingOnly = TRUE)
folder <- if (length(from)) from[1] else "https://raw.githubusercontent.com/jberon/cmt2e-evidence/main/data"
table_of <- function(name) read.csv(paste0(folder, "/", name, ".csv"), na.strings = "NR")   # NR: the paper does not say

# 1. One row for each person. A few people are in two papers, and are counted once.
rows <- table_of("analysis")
people <- subset(rows, count_this_person == "yes")
cat("1.", nrow(people), "people from", length(unique(rows$source_id)), "papers and", length(unique(people$family_key)), "families\n\n")

# 2. The age when it began, for each change with five people or more. Only ages that the paper gives as one number.
exact <- subset(people, onset_min_years == onset_max_years)
by_change <- function(x) {
  ages <- Filter(function(a) length(a) >= 5, split(x$onset_min_years, x$protein_change))
  t(sapply(ages, function(a) c(n = length(a), median = median(a), lowest = min(a), highest = max(a))))
}
cat("2. Age when it began, by change: people\n")
print(by_change(exact))

# 3. The same with one value for each family, because relatives are not separate evidence.
families <- aggregate(onset_min_years ~ family_key + protein_change, data = exact, FUN = median)
cat("\n3. Age when it began, by change: families\n")
print(by_change(families))

# 4. A sign by its standard name. "absent" means that the paper says it is not there. Most papers say nothing.
signs <- subset(table_of("phenotypes"), record_id %in% people$record_id)
arches <- unique(subset(signs, hpo_label == "Pes cavus", select = c(record_id, status)))
cat("\n4. High arches (pes cavus):", sum(arches$status == "present"), "have them,", sum(arches$status == "absent"), "do not, and for",
    nrow(people) - length(unique(arches$record_id)), "the paper does not say\n")

# 5. Two tables put together by record_id: the age at the first steps, with the words of the paper beside it.
steps <- subset(table_of("walking"), fact == "first steps" & !is.na(age_years), select = c(record_id, age_years, quote))
steps <- merge(people[c("record_id", "protein_change", "paper")], steps)
cat("\n5. First steps, for the", nrow(steps), "people whose paper gives the age\n")
print(steps[order(steps$age_years), ], row.names = FALSE, right = FALSE)

# 6. A chart: one dot for each person, saved in this folder.
often <- names(which(table(exact$protein_change) >= 5))
drawn <- subset(exact, protein_change %in% often)
drawn$protein_change <- reorder(factor(drawn$protein_change), drawn$onset_min_years, median)
pdf("age-when-it-began.pdf", width = 7, height = 4)
par(mar = c(4, 5, 1, 1))
stripchart(onset_min_years ~ protein_change, data = drawn, method = "stack", offset = 0.4, pch = 19, col = "#1d5fb4", las = 1, xlab = "Age when it began, in years")
invisible(dev.off())
cat("\n6. The chart is in age-when-it-began.pdf\n")
