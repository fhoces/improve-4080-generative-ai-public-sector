# From the answers of the survey to Table 1, Figures 1 to 3 and the tests in the text. Base R only.
#
#   Rscript code/analysis.R answers.csv result_folder [--switch=value ...]
#
# Layout of answers.csv: README.md. Written from the paper. It has never run on the authors' answers.
# Switches (default first):
#   --dk=middle|drop            "I don't know" joins the middle group, or leaves the base (C4)
#   --fig3=most_used|all_users  base of the three statements asked about the system used most (C5)
#   --admin=relative|points|yes_only   how time with AI is computed (C6)
#   --ttest=welch|equal         kind of t test (C7)
#   --t_on=share|scale          t test on agree / not agree, or on the scale from 1 to 5
#   --years=left|right          which edge a bin of years includes (C8)

args <- commandArgs(trailingOnly = TRUE)
flags <- grepl("^--", args); files <- args[!flags]
allowed <- list(dk = c("middle", "drop"), fig3 = c("most_used", "all_users"), admin = c("relative", "points", "yes_only"),
                ttest = c("welch", "equal"), t_on = c("share", "scale"), years = c("left", "right"))
opt <- lapply(allowed, `[`, 1)
for (f in args[flags]) {
  k <- sub("^--([^=]*)=.*$", "\\1", f); v <- sub("^[^=]*=", "", f)
  if (is.null(allowed[[k]]) || !v %in% allowed[[k]]) stop("unknown switch: ", f)
  opt[[k]] <- v
}
if (length(files) != 2) stop("usage: Rscript code/analysis.R answers.csv result_folder [--switch=value]")

# ---- read and check -------------------------------------------------------------------------------------------------
first <- readLines(files[1], n = 1)
d <- read.csv(files[1], skip = as.integer(startsWith(first, "MADE UP")), colClasses = "character", na.strings = "",
              check.names = FALSE, encoding = "UTF-8")
YN <- c("Yes", "No", "I don't know")
AG <- c("Strongly agree", "Agree", "Neither agree nor disagree", "Disagree", "Strongly disagree", "I don't know")
PROF <- c("NHS", "Schools", "Universities", "Social Care", "Emergency Services")
AGES <- c("Under 30", "30-34", "35-39", "40-44", "45-49", "50-59", "60 and over")
KINDS <- c("perc", "dec", "gen")
values <- c(list(country = c("England", "Scotland", "Northern Ireland", "Wales"), profession = PROF,
                 most_used = c("Perceptive", "Decision support", "Generative"), can_reduce = c("Yes", "No", "Not sure")),
            setNames(rep(list(YN), 6), c(paste0("aware_", KINDS), paste0("use_", KINDS))),
            list(freq_gen = c("Daily", "Weekly", "Every month", "Only once or twice before")),
            setNames(rep(list(AG), 9), c("guidance", "trust", "understand", "productivity", "risks", "accountable",
                                         "replace", "missing_out", "optimistic")))
need <- c("id", "gender", "age", "years", "name_gen", "admin_share", "reduce_by", names(values))
if (length(m <- setdiff(need, names(d)))) stop("missing columns: ", paste(m, collapse = ", "))
if (anyDuplicated(d$id) || anyNA(d$id)) stop("id is missing or repeated")
for (v in names(values)) if (length(b <- setdiff(na.omit(d[[v]]), values[[v]]))) stop("unknown answer in ", v, ": ", b[1])
num <- function(v, lo, hi) {
  x <- suppressWarnings(as.numeric(d[[v]]))
  if (any(is.na(x) & !is.na(d[[v]])) || any(x < lo | x > hi, na.rm = TRUE)) stop("bad number in ", v)
  x
}
if (all(d$age %in% AGES)) { age <- factor(d$age, AGES) } else {
  age <- cut(num("age", 18, 120), c(18, 30, 35, 40, 45, 50, 60, Inf), AGES, right = FALSE)
}
years <- num("years", 0, 80); admin <- num("admin_share", 0, 100); red <- num("reduce_by", 0, 100)
full <- c("profession", "country", paste0("aware_", KINDS), "can_reduce", "admin_share", "years", "replace", "missing_out", "optimistic")
for (v in full) if (anyNA(d[[v]])) stop("empty answers in ", v)
if (anyNA(age)) stop("empty answers in age")
asked <- function(v, who, label) if (any(is.na(d[[v]]) != !who)) stop(v, " must be filled for, and only for, ", label)
for (k in KINDS) asked(paste0("use_", k), d[[paste0("aware_", k)]] == "Yes", "people aware of that type")

# ---- who uses what (C1: every respondent is in the base; not asked, "No" and "I don't know" are not users) -----------
use <- sapply(KINDS, function(k) d[[paste0("use_", k)]] %in% "Yes")
aware <- sapply(KINDS, function(k) d[[paste0("aware_", k)]] == "Yes")
if (nrow(d) == 1) { use <- t(use); aware <- t(aware) }
gen <- use[, "gen"]; any_ai <- rowSums(use) > 0; several <- rowSums(use) > 1
asked("guidance", gen, "users of generative AI"); asked("trust", gen, "users of generative AI"); asked("freq_gen", gen, "users of generative AI")
for (v in c("understand", "productivity", "risks", "accountable")) asked(v, any_ai, "users of any AI")
asked("most_used", several, "users of more than one type"); asked("reduce_by", d$can_reduce == "Yes", "people who answered Yes to can_reduce")
main <- ifelse(several, d$most_used, c("Perceptive", "Decision support", "Generative")[max.col(use, "first")])
if (any(!use[cbind(which(any_ai), c(Perceptive = 1, `Decision support` = 2, Generative = 3)[main[any_ai]])])) stop("most_used names a type the person does not use")
# C3: ChatGPT among the names typed; a column coded by hand takes precedence
if ("chatgpt_coded" %in% names(d)) {
  if (any(!d$chatgpt_coded %in% c("0", "1"))) stop("chatgpt_coded must be 0 or 1")
  chatgpt <- d$chatgpt_coded == "1"
} else chatgpt <- gen & grepl("gpt", d$name_gen, ignore.case = TRUE)
if (any(chatgpt & !gen)) stop("chatgpt_coded is 1 for someone who does not use generative AI")

# ---- results ---------------------------------------------------------------------------------------------------------
res <- list()
put <- function(item, group, value, base) res[[length(res) + 1]] <<- data.frame(item, group, value, base)
share <- function(item, group, x, who = rep(TRUE, nrow(d))) put(item, group, if (any(who)) 100 * mean(x[who]) else NA, sum(who))
count <- function(item, f) for (l in levels(f)) put(item, l, sum(f == l), nrow(d))
prof <- factor(d$profession, PROF); country <- factor(d$country, values$country)
yb <- c("0-5", "5-10", "10-20", "20+")
ybin <- if (opt$years == "left") cut(years, c(0, 5, 10, 20, Inf), yb, right = FALSE) else cut(years, c(0, 5, 10, 20, Inf), yb, include.lowest = TRUE)

# Table 1
put("n", "all", nrow(d), nrow(d))
for (k in c("any", "gen", "dec", "perc")) {
  x <- if (k == "any") any_ai else use[, k]
  put(paste0("n_use_", k), "all", sum(x), nrow(d)); share(paste0("use_", k), "all", x)
}
gender <- ifelse(d$gender %in% c("Male", "Female"), d$gender, "Other or not given")
count("n_gender", factor(gender)); count("n_age", age); count("n_profession", prof); count("n_country", country); count("n_years", ybin)
put("years_mean", "all", mean(years), nrow(d)); put("years_sd", "all", sd(years), nrow(d))
# Figure 1
for (k in KINDS) { share(paste0("aware_", k), "all", aware[, k])
  for (p in PROF) { share(paste0("use_", k), p, use[, k], prof == p); share(paste0("aware_", k), p, aware[, k], prof == p) } }
# Text on use
for (g in c("Male", "Female")) share("use_gen", g, gen, gender == g)
for (a in c("Under 30", "60 and over")) share("use_gen", a, gen, age == a)
share("daily_or_weekly", "GenAI users", d$freq_gen %in% c("Daily", "Weekly"), gen)
put("n_chatgpt", "all", sum(chatgpt), nrow(d))
for (p in PROF) share("chatgpt", p, chatgpt, prof == p)
for (g in c("Male", "Female")) share("chatgpt", g, chatgpt, gender == g)
# Statements (C4)
three <- function(item, v, who, group) {
  a <- d[[v]]; if (opt$dk == "drop") who <- who & a != "I don't know"
  share(paste0(item, "_agree"), group, a %in% AG[1:2], who)
  share(paste0(item, "_middle"), group, a %in% AG[c(3, 6)], who)
  share(paste0(item, "_disagree"), group, a %in% AG[4:5], who)
}
for (p in PROF) three("productivity", "productivity", any_ai & prof == p, p)
f3 <- if (opt$fig3 == "most_used") any_ai & main %in% "Generative" else gen
for (v in c("risks", "understand", "accountable")) three(v, v, f3, "GenAI users")
for (v in c("trust", "guidance")) three(v, v, gen, "GenAI users")
all <- rep(TRUE, nrow(d))
for (v in c("replace", "missing_out", "optimistic")) { three(v, v, all, "all"); three(v, v, gen, "GenAI users"); three(v, v, !gen, "Not GenAI users") }
three("replace", "replace", prof == "Universities", "Universities")
# Figure 2, lower panel (C6)
r0 <- ifelse(d$can_reduce == "Yes", red, 0)
with_ai <- if (opt$admin == "points") pmax(admin - r0, 0) else admin * (1 - r0 / 100)
in2 <- if (opt$admin == "yes_only") d$can_reduce == "Yes" else all
mean_of <- function(item, group, x, who) put(item, group, if (any(who)) mean(x[who]) else NA, sum(who))
for (p in PROF) { w <- in2 & prof == p
  mean_of("admin_now", p, admin, w); mean_of("admin_with_ai", p, with_ai, w); mean_of("admin_change", p, with_ai - admin, w) }
for (g in list(list("GenAI users", gen), list("Not GenAI users", !gen))) {
  share("can_reduce_yes", g[[1]], d$can_reduce == "Yes", g[[2]]); mean_of("admin_change", g[[1]], with_ai - admin, in2 & g[[2]]) }
# Tests (C7)
anova_F <- function(item, y, g) { ok <- !is.na(g); g <- factor(g[ok])
  a <- if (nlevels(g) > 1) anova(lm(as.numeric(y[ok]) ~ g)) else NULL
  put(paste0("F_", item), "all", if (is.null(a)) NA else a$`F value`[1], sum(ok)); put(paste0("p_F_", item), "all", if (is.null(a)) NA else a$`Pr(>F)`[1], sum(ok)) }
anova_F("chatgpt_profession", chatgpt, prof); anova_F("chatgpt_gender", chatgpt, ifelse(gender %in% c("Male", "Female"), gender, NA))
anova_F("chatgpt_age", chatgpt, age); anova_F("chatgpt_years", chatgpt, ybin)
for (v in c("replace", "missing_out", "optimistic")) {
  a <- d[[v]]; y <- if (opt$t_on == "share") as.numeric(a %in% AG[1:2]) else 6 - match(a, AG)
  if (opt$t_on == "scale" || opt$dk == "drop") y[a == "I don't know"] <- NA
  tt <- tryCatch(t.test(y[gen], y[!gen], var.equal = opt$ttest == "equal"), error = function(e) NULL)
  put(paste0("t_", v), "all", if (is.null(tt)) NA else unname(tt$statistic), sum(!is.na(y))); put(paste0("p_t_", v), "all", if (is.null(tt)) NA else tt$p.value, sum(!is.na(y)))
}
chi <- function(item, g) { ok <- !is.na(g); x <- suppressWarnings(chisq.test(table(factor(g[ok]), gen[ok]), correct = FALSE))
  put(paste0("chi2_use_gen_", item), "all", unname(x$statistic), sum(ok)); put(paste0("p_chi2_use_gen_", item), "all", x$p.value, sum(ok)) }
chi("profession", prof); chi("gender", ifelse(gender %in% c("Male", "Female"), gender, NA)); chi("age", age); chi("years", ybin)

dir.create(files[2], showWarnings = FALSE, recursive = TRUE)
r <- do.call(rbind, res)
write.csv(r, file.path(files[2], "results.csv"), row.names = FALSE)
writeLines(paste0(names(opt), "=", unlist(opt)), file.path(files[2], "switches.txt"))
cat("written:", file.path(files[2], "results.csv"), "\n")
