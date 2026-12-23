# For a holder of the answers: the result of analysis.R beside the printed numbers.
#   Rscript code/compare.R result_folder [inputs/printed_targets.csv]
# Main output: share of all respondents who use generative AI, printed 22.28 (209 of 938).
# Rule: within 4 percent (21.39 to 23.17) AND 22.28 when rounded to two decimals.
args <- commandArgs(trailingOnly = TRUE)
r <- read.csv(file.path(args[1], "results.csv")); p <- read.csv(if (length(args) > 1) args[2] else "inputs/printed_targets.csv")
m <- merge(p, r, by = c("item", "group"), all.x = TRUE, sort = FALSE)
m$rounds <- abs(m$value - m$printed) <= 0.5 * 10^-m$decimals + 1e-9
m$within_4_percent <- abs(m$value - m$printed) <= 0.04 * abs(m$printed) + 1e-9
write.csv(m, file.path(args[1], "comparison.csv"), row.names = FALSE)
cat("printed numbers:", nrow(p), " with a result:", sum(!is.na(m$value)), " equal when rounded:", sum(m$rounds, na.rm = TRUE), "\n")
x <- m[m$item == "use_gen" & m$group == "all", ]
cat("MAIN OUTPUT:", if (isTRUE(x$rounds) && isTRUE(x$within_4_percent)) "match" else "no match", "\n")
