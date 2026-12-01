# Réplica fiel del análisis publicado (caret + randomForest, CV repetida 4-fold x 100)
# (a) "original": misma semilla y llamada que estadistica_lucas.Rmd (folds propios de caret)
# (b) "shared":   mismo modelo, pero con las particiones compartidas de folds.csv,
#                 para comparar de forma pareada con los modelos nuevos.
# Se guardan las probabilidades fuera de fold (OOF) del mejor mtry de cada modelo.
suppressPackageStartupMessages({library(caret); library(randomForest)})
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("--file=", "", args[grep("--file=", args)])))
out  <- file.path(dirname(here), "results")

tabla <- read.csv(file.path(here, "ecoaerea.csv"), stringsAsFactors = FALSE)
for (v in c("Sexo","SAOS","MallampatiFactor","Mallampati_3_o_Mayor","DTM6CM","Mordida","Cormack_3_o_Mayor"))
  tabla[[v]] <- as.factor(tabla[[v]])   # igual que el Rmd original (DTM6CM conserva el nivel "Si " con espacio)

forms <- list(
  clasico   = Cormack_3_o_Mayor ~ MallampatiFactor + DTM6CM + Mordida + Edad,
  eco_abc   = Cormack_3_o_Mayor ~ ECO_a_b_b,
  combinado = Cormack_3_o_Mayor ~ ECO_a_b_b + MallampatiFactor + DTM6CM + Mordida + Edad)

fit <- function(f, ctrl) {
  set.seed(100)
  m <- train(form = f, metric = "ROC", data = tabla, trControl = ctrl,
             preProc = c("center","scale"), method = "rf")
  p <- merge(m$pred, m$bestTune)
  data.frame(row = p$rowIndex - 1, resample = p$Resample, prob = p$Si, mtry = m$bestTune$mtry)
}

# (a) original
set.seed(100)
ctrl_a <- trainControl(method = "repeatedcv", number = 4, repeats = 100,
                       summaryFunction = twoClassSummary, classProbs = TRUE, savePredictions = TRUE)
for (n in names(forms)) {
  if (file.exists(file.path(out, paste0("oof_R_original_", n, ".csv")))) next  # ya calculado
  p <- fit(forms[[n]], ctrl_a)
  p$rep <- as.integer(sub(".*Rep", "", p$resample)) - 1
  write.csv(p, file.path(out, paste0("oof_R_original_", n, ".csv")), row.names = FALSE)
  cat(n, "original done, mtry =", p$mtry[1], "\n")
}

# (b) particiones compartidas
fo <- read.csv(file.path(here, "folds.csv"))
keys <- unique(fo[, c("rep","fold")])
idx_out <- lapply(seq_len(nrow(keys)), function(k) as.integer(fo$row[fo$rep == keys$rep[k] & fo$fold == keys$fold[k]] + 1L))
idx_in  <- lapply(idx_out, function(o) as.integer(setdiff(seq_len(nrow(tabla)), o)))
nm <- sprintf("R%03d_F%d", keys$rep, keys$fold); names(idx_in) <- nm; names(idx_out) <- nm
ctrl_b <- trainControl(method = "cv", index = idx_in, indexOut = idx_out,
                       summaryFunction = twoClassSummary, classProbs = TRUE, savePredictions = TRUE)
for (n in names(forms)) {
  p <- fit(forms[[n]], ctrl_b)
  p$rep <- as.integer(substr(p$resample, 2, 4))
  write.csv(p, file.path(out, paste0("oof_R_shared_", n, ".csv")), row.names = FALSE)
  cat(n, "shared done, mtry =", p$mtry[1], "\n")
}
