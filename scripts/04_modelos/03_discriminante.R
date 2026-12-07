# Análisis discriminante de las tipologías (Fase 4, etapa 3 del PRD)
#
# Lee data/processed/tipologias_municipio.csv (02_clustering.R), factores_municipio.csv y
# corte_municipio.csv, más outputs/fase3/kmo_msa_por_variable.csv (variables de los 3 bloques).
#
# A. Validación con los 8 factores (la entrada del clustering):
#    supuestos (Mardia y Henze-Zirkler por tipología, M de Box), Wilks y Pillai (MANOVA), LDA y QDA con
#    validación cruzada dejando uno fuera, matriz de confusión, kappa, Q de Press y criterios de azar.
#    Como las tipologías salieron de estas variables, una exactitud alta es esperable: lo que importa es
#    cuánto supera al azar y qué tan estable es (sensibilidad sin los atípicos multivariados, F5).
# B. Qué variables originales separan más las tipologías:
#    1. Univariado: F de ANOVA, eta cuadrada y Kruskal-Wallis por variable.
#    2. Selección hacia adelante por lambda de Wilks (F parcial con p < 0.05), LDA con esas variables y
#       coeficientes de estructura (correlación de cada variable con las funciones discriminantes).
#    3. Exactitud honesta con validación cruzada anidada: la selección se repite sin el municipio que se
#       predice; se reporta cuántas veces entra cada variable. QDA con las variables elegidas.
#
# Salidas: outputs/fase4/discriminante_*.csv, discriminante_resumen.json, figuras fig_05 y fig_06.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/03_discriminante.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(MASS); library(biotools); library(MVN); library(jsonlite) })
set.seed(20261204)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
dir.create(file.path(out, "figuras"), showWarnings = FALSE, recursive = TRUE)
r3 <- function(x) round(x, 3)
P_ENTRA <- 0.05

T <- read.csv(file.path(raiz, "data/processed/tipologias_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
F <- read.csv(file.path(raiz, "data/processed/factores_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
K <- read.csv(file.path(raiz, "data/processed/corte_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
NOM <- read.csv(file.path(out, "pca_factores_nombres.csv"), encoding = "UTF-8")
MSA <- read.csv(file.path(raiz, "outputs/fase3/kmo_msa_por_variable.csv"), encoding = "UTF-8")
stopifnot(identical(T$cvegeo, F$cvegeo), identical(T$cvegeo, K$cvegeo))
g <- factor(T$tipologia)
G <- nlevels(g); n <- length(g)
FAC <- NOM$columna
MSA3 <- MSA[MSA$bloque %in% c("estructural", "social", "clima"), ]
ORIG <- MSA3$variable[!is.na(MSA3$msa_final)]
NOM_T <- tapply(T$nombre_tipologia, g, `[`, 1)

# ------------------------------------------------------------------ utilidades
wilks <- function(X, g) {
  X <- as.matrix(X)
  W <- crossprod(X - apply(X, 2, function(x) ave(x, g)))
  Tt <- crossprod(scale(X, scale = FALSE))
  det(W) / det(Tt)
}
metricas <- function(obs, pred) {
  cm <- table(observada = obs, predicha = factor(pred, levels = levels(obs)))
  acc <- sum(diag(cm)) / sum(cm)
  pe <- sum(rowSums(cm) * colSums(cm)) / sum(cm)^2
  nc <- sum(diag(cm)); N <- sum(cm); k <- nlevels(obs)
  list(cm = cm, exactitud = acc, kappa = (acc - pe) / (1 - pe),
       q_press = (N - nc * k)^2 / (N * (k - 1)),
       sensibilidad = diag(cm) / rowSums(cm))
}
normalidad <- function(X, g) {
  do.call(rbind, lapply(levels(g), function(l) {
    Xi <- as.data.frame(X[g == l, , drop = FALSE])
    mar <- tryCatch(mvn(Xi, mvn_test = "mardia", descriptives = FALSE)$multivariate_normality, error = function(e) NULL)
    hz <- tryCatch(mvn(Xi, mvn_test = "hz", descriptives = FALSE)$multivariate_normality, error = function(e) NULL)
    pcol <- function(d) if (is.null(d)) NA else d[[grep("^p", names(d), ignore.case = TRUE)[1]]]
    pm <- pcol(mar)
    data.frame(tipologia = l, n = nrow(Xi), mardia_asimetria_p = pm[1], mardia_curtosis_p = pm[2],
               henze_zirkler_p = pcol(hz)[1])
  }))
}
# Orienta cada función discriminante para que la tipología 1 tenga media positiva
orienta_ld <- function(S, g) sign(sapply(seq_len(ncol(S)), function(j) mean(S[g == levels(g)[1], j])))
canonica <- function(S, g) sapply(seq_len(ncol(S)), function(j) sqrt(summary(lm(S[, j] ~ g))$r.squared))

seleccion_wilks <- function(X, g, p_entra = P_ENTRA) {
  sel <- character(0); L0 <- 1; pasos <- list(); G <- nlevels(g); n <- nrow(X)
  repeat {
    cand <- setdiff(colnames(X), sel)
    if (!length(cand) || n - G - length(sel) < 2) break
    L <- sapply(cand, function(v) { x <- tryCatch(wilks(X[, c(sel, v), drop = FALSE], g), error = function(e) NA)
                                    if (is.finite(x) && x > 1e-12) x else NA })
    if (all(is.na(L))) break
    v <- names(which.min(L)); lp <- L[[v]] / L0; p <- length(sel)
    Fp <- ((n - G - p) / (G - 1)) * (1 - lp) / lp
    pv <- pf(Fp, G - 1, n - G - p, lower.tail = FALSE)
    if (pv >= p_entra) break
    sel <- c(sel, v); L0 <- L[[v]]
    pasos[[length(pasos) + 1]] <- data.frame(paso = length(sel), variable = v, wilks = L0, f_parcial = Fp, p = pv)
  }
  list(sel = sel, pasos = do.call(rbind, pasos))
}

azar <- list(proporcional = sum(prop.table(table(g))^2), maximo = max(prop.table(table(g))))
RES <- list(n = n, tamanos = as.list(table(g)), nombres = as.list(NOM_T),
            azar = lapply(azar, r3))

# ------------------------------------------------------------------ A. con los 8 factores
XA <- scale(F[, FAC])
norm_A <- normalidad(XA, g)
box_A <- boxM(XA, g)
man_A <- manova(XA ~ g)
lda_A <- lda(XA, g)
SA <- XA %*% lda_A$scaling; sA <- orienta_ld(SA, g); SA <- sweep(SA, 2, sA, `*`)
cvA_lda <- lda(XA, g, CV = TRUE)$class
cvA_qda <- qda(XA, g, CV = TRUE)$class
mA_lda <- metricas(g, cvA_lda); mA_qda <- metricas(g, cvA_qda)
mA_res <- metricas(g, predict(lda_A)$class)
estr_A <- cor(XA, SA)
# sensibilidad sin atípicos multivariados (marca de 02_clustering.R)
s <- !T$atipico_mcd
mA_sin <- metricas(droplevels(g[s]), lda(XA[s, ], droplevels(g[s]), CV = TRUE)$class)

RES$A_factores <- list(
  normalidad_por_tipologia = norm_A,
  box_m = list(chi2 = r3(unname(box_A$statistic)), gl = unname(box_A$parameter), p = signif(box_A$p.value, 3)),
  wilks = list(lambda = r3(summary(man_A, test = "Wilks")$stats[1, 2]),
               p = signif(summary(man_A, test = "Wilks")$stats[1, 6], 3)),
  pillai = list(traza = r3(summary(man_A, test = "Pillai")$stats[1, 2]),
                p = signif(summary(man_A, test = "Pillai")$stats[1, 6], 3)),
  proporcion_traza = r3(lda_A$svd^2 / sum(lda_A$svd^2)), correlacion_canonica = r3(canonica(SA, g)),
  exactitud_resustitucion = r3(mA_res$exactitud),
  lda_loo = list(exactitud = r3(mA_lda$exactitud), kappa = r3(mA_lda$kappa), q_press = r3(mA_lda$q_press),
                 sensibilidad = as.list(r3(mA_lda$sensibilidad))),
  qda_loo = list(exactitud = r3(mA_qda$exactitud), kappa = r3(mA_qda$kappa),
                 sensibilidad = as.list(r3(mA_qda$sensibilidad))),
  lda_loo_sin_atipicos = list(n = sum(s), exactitud = r3(mA_sin$exactitud), kappa = r3(mA_sin$kappa)),
  mal_clasificados_lda = T$municipio[cvA_lda != g])

# ------------------------------------------------------------------ B. variables originales
XB <- scale(K[, ORIG])
uni <- do.call(rbind, lapply(ORIG, function(v) {
  a <- summary(aov(XB[, v] ~ g))[[1]]
  data.frame(variable = v, bloque = MSA3$bloque[match(v, MSA3$variable)],
             f_anova = a$`F value`[1], p_anova = a$`Pr(>F)`[1], eta2 = a$`Sum Sq`[1] / sum(a$`Sum Sq`),
             kruskal_p = kruskal.test(XB[, v], g)$p.value,
             t(sapply(levels(g), function(l) mean(K[g == l, v]))))
}))
names(uni)[grep("^X[0-9]+$", names(uni))] <- paste0("media_t", levels(g))
uni <- uni[order(-uni$eta2), ]

st <- seleccion_wilks(XB, g)
SEL <- st$sel
lda_B <- lda(XB[, SEL], g)
SB <- XB[, SEL, drop = FALSE] %*% lda_B$scaling; sB <- orienta_ld(SB, g); SB <- sweep(SB, 2, sB, `*`)
estr_B <- cor(XB, SB)                      # estructura para las 41 variables, no solo las elegidas
coef_B <- sweep(lda_B$scaling, 2, sB, `*`)
# coeficientes estandarizados con la desviación estándar dentro de grupos
sd_w <- sqrt(diag(crossprod(XB[, SEL] - apply(XB[, SEL], 2, function(x) ave(x, g)))) / (n - G))
coef_B_std <- coef_B * sd_w
box_B <- boxM(XB[, SEL], g)
norm_B <- normalidad(XB[, SEL], g)
mB_res <- metricas(g, predict(lda_B)$class)
mB_loo_sesgo <- metricas(g, lda(XB[, SEL], g, CV = TRUE)$class)   # selección con todos: optimista
qda_ok <- length(SEL) < min(table(g)) - 1
mB_qda <- if (qda_ok) metricas(g, qda(XB[, SEL], g, CV = TRUE)$class) else NULL

# validación cruzada anidada (dejando uno fuera, con selección dentro de cada pliegue)
pred_n <- factor(rep(NA, n), levels = levels(g)); veces <- setNames(integer(length(ORIG)), ORIG)
for (i in seq_len(n)) {
  si <- seleccion_wilks(XB[-i, ], g[-i])$sel
  veces[si] <- veces[si] + 1
  pred_n[i] <- predict(lda(XB[-i, si, drop = FALSE], g[-i]), XB[i, si, drop = FALSE])$class
}
mB_anid <- metricas(g, pred_n)

RES$B_originales <- list(
  variables_candidatas = length(ORIG), seleccionadas = SEL, pasos = st$pasos,
  wilks_final = r3(tail(st$pasos$wilks, 1)),
  proporcion_traza = r3(lda_B$svd^2 / sum(lda_B$svd^2)), correlacion_canonica = r3(canonica(SB, g)),
  normalidad_por_tipologia = norm_B,
  box_m = list(chi2 = r3(unname(box_B$statistic)), gl = unname(box_B$parameter), p = signif(box_B$p.value, 3)),
  exactitud_resustitucion = r3(mB_res$exactitud),
  lda_loo_seleccion_con_todos = r3(mB_loo_sesgo$exactitud),
  lda_loo_anidada = list(exactitud = r3(mB_anid$exactitud), kappa = r3(mB_anid$kappa), q_press = r3(mB_anid$q_press),
                         sensibilidad = as.list(r3(mB_anid$sensibilidad))),
  qda_loo = if (qda_ok) list(exactitud = r3(mB_qda$exactitud), kappa = r3(mB_qda$kappa),
                             sensibilidad = as.list(r3(mB_qda$sensibilidad))) else "no: más variables que casos por grupo",
  seleccion_en_pliegues = as.list(sort(veces[veces > 0], decreasing = TRUE) / n),
  top_estructura_ld1 = as.list(r3(head(estr_B[order(-abs(estr_B[, 1])), 1], 10))),
  top_estructura_ld2 = if (ncol(estr_B) > 1) as.list(r3(head(estr_B[order(-abs(estr_B[, 2])), 2], 10))) else NULL,
  mal_clasificados_anidada = T$municipio[pred_n != g])

# ------------------------------------------------------------------ salidas
wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
cm_tab <- function(m, modelo) data.frame(modelo = modelo, as.data.frame(m$cm))
wcsv(rbind(cm_tab(mA_lda, "A factores, LDA LOO"), cm_tab(mA_qda, "A factores, QDA LOO"),
           cm_tab(mB_anid, "B originales, LDA LOO anidada"),
           if (qda_ok) cm_tab(mB_qda, "B originales, QDA LOO")), "discriminante_confusion.csv")
ld_names <- function(k) paste0("LD", seq_len(k))
wcsv(data.frame(modelo = "A factores", variable = FAC, nombre = NOM$nombre,
                setNames(as.data.frame(sweep(lda_A$scaling, 2, sA, `*`)), paste0("coef_", ld_names(ncol(SA)))),
                setNames(as.data.frame(estr_A), paste0("estructura_", ld_names(ncol(SA))))),
     "discriminante_coef_factores.csv")
wcsv(data.frame(variable = ORIG, seleccionada = ORIG %in% SEL,
                setNames(as.data.frame(estr_B), paste0("estructura_", ld_names(ncol(SB)))),
                setNames(as.data.frame(coef_B_std[match(ORIG, SEL), , drop = FALSE]),
                         paste0("coef_std_", ld_names(ncol(SB)))),
                veces_en_pliegues = veces[ORIG]), "discriminante_coef_originales.csv")
wcsv(uni, "discriminante_univariado.csv")
wcsv(st$pasos, "discriminante_seleccion_wilks.csv")
wcsv(rbind(data.frame(modelo = "A factores", norm_A), data.frame(modelo = "B originales", norm_B)),
     "discriminante_normalidad.csv")
wcsv(data.frame(T[, c("cvegeo", "municipio", "tipologia", "nombre_tipologia")],
                setNames(as.data.frame(SA), paste0("A_", ld_names(ncol(SA)))), A_lda_loo = cvA_lda, A_qda_loo = cvA_qda,
                setNames(as.data.frame(SB), paste0("B_", ld_names(ncol(SB)))), B_lda_loo_anidada = pred_n),
     "discriminante_puntajes.csv")
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null", dataframe = "rows"),
           file.path(out, "discriminante_resumen.json"), useBytes = TRUE)

# ------------------------------------------------------------------ figuras
COL <- c("#1f4e79", "#c0504d", "#2e7d32")
png(file.path(out, "figuras", "fig_05_discriminante_planos.png"), width = 2400, height = 1050, res = 200)
par(mfrow = c(1, 2), mar = c(4.2, 4.2, 3, 1))
for (m in list(list(S = SA, pr = cvA_lda, t = "Con los 8 factores"),
               list(S = SB, pr = pred_n, t = sprintf("Con %d variables originales", length(SEL))))) {
  mal <- m$pr != g
  plot(m$S[, 1], m$S[, 2], col = COL[g], pch = ifelse(mal, 4, 19), cex = ifelse(mal, 1.3, 0.9),
       xlab = "LD1", ylab = "LD2", main = m$t)
  text(m$S[mal, 1], m$S[mal, 2], T$municipio[mal], pos = 3, cex = 0.5)
  if (m$t == "Con los 8 factores") legend("topleft", bty = "n", cex = 0.75, pch = c(19, 19, 19, 4),
                                           col = c(COL, "grey30"), legend = c(NOM_T, "mal clasificado (LOO)"))
}
invisible(dev.off())

png(file.path(out, "figuras", "fig_06_discriminante_estructura.png"), width = 2400, height = 1300, res = 200)
ET <- read.csv("scripts/04_modelos/etiquetas_variables.csv", fileEncoding = "UTF-8")
ET <- setNames(ET$etiqueta, ET$variable)
par(mfrow = c(1, ncol(estr_B)), mar = c(4.2, 17, 3, 1))
for (j in seq_len(ncol(estr_B))) {
  e <- head(estr_B[order(-abs(estr_B[, j])), j], 15)
  barplot(rev(e), names.arg = ET[rev(names(e))], horiz = TRUE, las = 1, cex.names = 0.7, xlim = c(-1, 1),
          col = ifelse(rev(names(e)) %in% SEL, "#1f4e79", "#9fb7cf"),
          main = sprintf("Función discriminante %d", j), xlab = "Correlación con la función")
  abline(v = 0, col = "grey40")
}
invisible(dev.off())
cat("listo:", length(SEL), "variables elegidas\n")
