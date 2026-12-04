# Curva de aprendizaje del random forest clásico publicado (referencia).
# Mismo modelo que 01_replicate_caret.R (caret + randomForest, fórmula con factores -> variables indicadoras,
# preProc center/scale, 500 árboles), pero con mtry FIJO = 2, el valor que eligió caret en el modelo publicado
# (y en la réplica con particiones compartidas), sin bucle interno, igual que el resto de modelos de la curva.
# Lee las submuestras de entrenamiento y las particiones de evaluación que escribe 06_learning_curve.py
# (results/curva_aprendizaje_submuestras.csv) y devuelve las probabilidades fuera de partición
# (results/curva_aprendizaje_rf_oof.csv). Lo llama 06_learning_curve.py.
suppressPackageStartupMessages({library(caret); library(randomForest); library(parallel)})
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("--file=", "", args[grep("--file=", args)])))
out  <- file.path(dirname(here), "results")

tabla <- read.csv(file.path(here, "ecoaerea.csv"), stringsAsFactors = FALSE)
for (v in c("Sexo","SAOS","MallampatiFactor","Mallampati_3_o_Mayor","DTM6CM","Mordida","Cormack_3_o_Mayor"))
  tabla[[v]] <- as.factor(tabla[[v]])   # igual que el Rmd original y que 01_replicate_caret.R
f <- Cormack_3_o_Mayor ~ MallampatiFactor + DTM6CM + Mordida + Edad

s <- read.csv(file.path(out, "curva_aprendizaje_submuestras.csv"))
claves <- unique(s[, c("fraccion", "rep", "fold")])
ctrl <- trainControl(method = "none", classProbs = TRUE)

uno <- function(k) {
  cl <- claves[k, ]
  g  <- s[s$fraccion == cl$fraccion & s$rep == cl$rep & s$fold == cl$fold, ]
  tr <- g$row[g$conjunto == "entreno"] + 1L; te <- g$row[g$conjunto == "test"] + 1L
  set.seed(100000L * round(cl$fraccion * 100) + 100L * cl$rep + cl$fold)
  m <- suppressWarnings(train(form = f, data = tabla[tr, ], method = "rf", preProc = c("center", "scale"),
                              metric = "ROC", trControl = ctrl, tuneGrid = data.frame(mtry = 2)))
  data.frame(fraccion = cl$fraccion, rep = cl$rep, fold = cl$fold, row = te - 1L,
             prob = predict(m, tabla[te, ], type = "prob")[, "Si"])
}
res <- do.call(rbind, mclapply(seq_len(nrow(claves)), uno, mc.cores = max(1L, detectCores())))
write.csv(res, file.path(out, "curva_aprendizaje_rf_oof.csv"), row.names = FALSE)
cat("RF clásico: ", nrow(claves), " ajustes\n", sep = "")
