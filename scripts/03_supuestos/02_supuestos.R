# Supuestos y calidad (Fase 3, paso 2)
#
# Lee data/processed/panel_modelado_municipio_anio.csv y corte_municipio.csv (los escribe
# 01_panel_modelado.py) y deja en outputs/fase3/ las tablas y supuestos_resumen.json.
#
# A. Panel municipio-año (base de las etapas 4 y 5 del PRD)
#    A1. Clima del mismo año contra el del año anterior (D2): el mismo modelo con efectos fijos
#        de municipio y año, en las 3 ventanas de floración; gana el menor AIC.
#    A2. Escala del rendimiento: Box-Cox con los mismos efectos fijos, y normalidad de residuos
#        en nivel y en logaritmo.
#    A3. Diagnósticos del modelo elegido (tabla de supuestos del PRD, etapa 4): RESET, Shapiro,
#        Breusch-Pagan, Wooldridge, VIF, Cook. Sensibilidad: sin imputados (D1), sin atípicos y
#        con regresión robusta (D3), y tres tipos de error estándar.
# B. Corte transversal por municipio (base de PCA, clustering y LDA)
#    B1. Pares casi idénticos, KMO y MSA (se quitan variables con MSA < 0.5) y Bartlett, por bloque.
#    B2. Normalidad univariada y multivariada (Mardia y Henze-Zirkler).
#    B3. Atípicos multivariados con distancia de Mahalanobis robusta (MCD).
#
# Ejecutar desde la raíz: Rscript scripts/03_supuestos/02_supuestos.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))   # ver instalar_paquetes.R
suppressPackageStartupMessages({
  library(fixest); library(lmtest); library(sandwich); library(car); library(plm)
  library(psych); library(MVN); library(robustbase); library(MASS); library(jsonlite)
})
set.seed(20261204)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase3")
dir.create(out, showWarnings = FALSE, recursive = TRUE)
RES <- list()
r3 <- function(x) round(x, 3)

P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
P$fm <- factor(P$cvegeo); P$fa <- factor(P$anio)

# ------------------------------------------------------------------ A1. clima t contra t-1
ventanas <- c("prim", "mam", "fmam")
clima_vars <- function(w, pref = "") paste0(pref, c("ppt_anual", "tmax_media_anual", "tmin_media_anual",
                                                     paste0("ppt_", w), paste0("tmax_max_", w), paste0("tmin_min_", w)))
todas <- unique(unlist(lapply(ventanas, function(w) c(clima_vars(w), clima_vars(w, "ant_")))))
# misma muestra para todos los modelos: rendimiento observado y clima completo
M <- P[!is.na(P$ln_rend) & complete.cases(P[, todas]), ]
M$rend <- exp(M$ln_rend)
aic <- list()
for (yv in c("ln_rend", "rend")) for (w in ventanas) {
  for (esp in c("t", "t-1", "t y t-1")) {
    x <- switch(esp, "t" = clima_vars(w), "t-1" = clima_vars(w, "ant_"),
                "t y t-1" = c(clima_vars(w), clima_vars(w, "ant_")))
    f <- as.formula(paste(yv, "~", paste(x, collapse = " + "), "| cvegeo + anio"))
    m <- feols(f, data = M, cluster = ~cvegeo)
    aic[[length(aic) + 1]] <- data.frame(escala = yv, ventana = w, clima = esp, k = length(x), n = nobs(m),
                                         aic = AIC(m), bic = BIC(m), r2_dentro = r2(m, "wr2"))
  }
}
aic <- do.call(rbind, aic)
aic$delta_aic <- aic$aic - ave(aic$aic, aic$escala, FUN = min)
aic <- aic[order(aic$escala, aic$aic), ]
write.csv(aic, file.path(out, "clima_t_vs_t1_aic.csv"), row.names = FALSE)
gan_niv <- aic[aic$clima != "t y t-1" & aic$escala == "rend", ][1, ]
aic <- aic[aic$escala == "ln_rend", ]
# D2 compara t contra t-1; "t y t-1" se reporta como referencia
gan <- aic[aic$clima != "t y t-1", ][1, ]
X <- if (gan$clima == "t") clima_vars(gan$ventana) else clima_vars(gan$ventana, "ant_")
RES$clima_t_vs_t1 <- list(
  n = gan$n, ganador = list(ventana = gan$ventana, clima = gan$clima, aic = r3(gan$aic)),
  tabla = lapply(split(aic, seq_len(nrow(aic))), function(r) list(ventana = r$ventana, clima = r$clima,
               delta_aic = r3(r$delta_aic), r2_dentro = r3(r$r2_dentro))),
  ambos_mejor_que_ganador = r3(min(aic$aic[aic$clima == "t y t-1"]) - gan$aic),
  ganador_en_nivel = list(ventana = gan_niv$ventana, clima = gan_niv$clima),
  t1_menos_t_aic_por_ventana = as.list(sapply(ventanas, function(w) r3(aic$aic[aic$ventana == w & aic$clima == "t-1"] -
                                                                        aic$aic[aic$ventana == w & aic$clima == "t"]))),
  variables = X)
names(RES$clima_t_vs_t1$tabla) <- NULL

# ------------------------------------------------------------------ A2. escala del rendimiento
f_lm <- function(y, x) as.formula(paste(y, "~", paste(x, collapse = " + "), "+ fm + fa"))
bc <- boxcox(lm(f_lm("rend", X), data = M), lambda = seq(-1, 1.5, 0.01), plotit = FALSE)
lam <- bc$x[which.max(bc$y)]
ic <- range(bc$x[bc$y > max(bc$y) - qchisq(0.95, 1) / 2])
write.csv(data.frame(lambda = bc$x, loglik = bc$y), file.path(out, "boxcox_perfil.csv"), row.names = FALSE)
desc_res <- function(m) {
  e <- residuals(m)
  list(asimetria = r3(psych::skew(e)), curtosis_exceso = r3(psych::kurtosi(e)),
       shapiro_W = r3(shapiro.test(e)$statistic), shapiro_p = signif(shapiro.test(e)$p.value, 3))
}
m_niv <- lm(f_lm("rend", X), data = M)
m_log <- lm(f_lm("ln_rend", X), data = M)
write.csv(data.frame(nivel = rstandard(m_niv), log = rstandard(m_log)), file.path(out, "residuos_nivel_log.csv"),
          row.names = FALSE)
RES$escala <- list(boxcox_lambda = lam, boxcox_ic95 = ic, incluye_0_log = ic[1] <= 0 & ic[2] >= 0,
                   incluye_1_nivel = ic[1] <= 1 & ic[2] >= 1,
                   residuos_nivel = desc_res(m_niv), residuos_log = desc_res(m_log))

# ------------------------------------------------------------------ A3. diagnósticos del modelo elegido
y_esc <- "ln_rend"   # se confirma abajo con Box-Cox; si lambda cerca de 1 se reportaría en nivel
m <- m_log
n <- nobs(m)
reset <- resettest(m, power = 2:3, type = "fitted")
bp <- bptest(m)
# Wooldridge (prueba de correlación serial en panel con efectos fijos), con dummies de año
pd <- pdata.frame(M, index = c("cvegeo", "anio"))
fw <- as.formula(paste("ln_rend ~", paste(X, collapse = " + "), "+ factor(anio)"))
wool <- pwartest(fw, data = pd)
# VIF del clima después de quitar los efectos de municipio y año (lo que identifica el modelo)
dm <- as.data.frame(demean(as.matrix(M[, c("ln_rend", X)]), M[, c("cvegeo", "anio")]))
vif_x <- vif(lm(as.formula(paste("ln_rend ~", paste(X, collapse = " + "))), data = dm))
cook <- cooks.distance(m)
lev <- hatvalues(m)
RES$diagnosticos <- list(
  modelo = paste("ln_rend ~", paste(X, collapse = " + "), "| municipio + año"), n = n,
  reset = list(F = r3(unname(reset$statistic)), p = signif(reset$p.value, 3)),
  shapiro = RES$escala$residuos_log,
  breusch_pagan = list(BP = r3(unname(bp$statistic)), p = signif(bp$p.value, 3)),
  wooldridge = list(F = r3(unname(wool$statistic)), p = signif(wool$p.value, 3)),
  vif = as.list(r3(vif_x)), vif_max = r3(max(vif_x)),
  cook_mayor_4n = sum(cook > 4 / n), cook_max = r3(max(cook)),
  leverage_mayor_3p_n = sum(lev > 3 * mean(lev)))
# Las mismas pruebas en nivel, para comparar las escalas
pdn <- pd; fwn <- update(fw, rend ~ .)
RES$diagnosticos_nivel <- list(
  reset_p = signif(resettest(m_niv, power = 2:3, type = "fitted")$p.value, 3),
  breusch_pagan_p = signif(bptest(m_niv)$p.value, 3),
  wooldridge_p = signif(pwartest(fwn, data = pdn)$p.value, 3),
  cook_mayor_4n = sum(cooks.distance(m_niv) > 4 / n))
# Acción del PRD si falla RESET: términos cuadráticos en temperatura (centrados)
Mq <- M
for (v in c("tmax_media_anual", "tmin_media_anual")) Mq[[paste0(v, "_c2")]] <- (M[[v]] - mean(M[[v]]))^2
Xq <- c(X, "tmax_media_anual_c2", "tmin_media_anual_c2")
mq <- lm(f_lm("ln_rend", Xq), data = Mq); mqn <- lm(f_lm("rend", Xq), data = Mq)
RES$cuadraticos <- list(
  log = list(reset_p = signif(resettest(mq, power = 2:3, type = "fitted")$p.value, 3), delta_aic = r3(AIC(mq) - AIC(m))),
  nivel = list(reset_p = signif(resettest(mqn, power = 2:3, type = "fitted")$p.value, 3),
               delta_aic = r3(AIC(mqn) - AIC(m_niv))))
write.csv(data.frame(cvegeo = M$cvegeo, anio = M$anio, cook = cook, leverage = lev, atipico_rend = M$atipico_rend),
          file.path(out, "influencia_modelo_base.csv"), row.names = FALSE)

# Sensibilidad de los coeficientes del clima
ffe <- function(y) as.formula(paste(y, "~", paste(X, collapse = " + "), "| cvegeo + anio"))
fit <- function(y, d, vc = ~cvegeo) feols(ffe(y), data = d, vcov = vc)
D_mod <- P[complete.cases(P[, X]) & !is.na(P$ln_rend_mod), ]
esp <- list(
  "base (observados)" = fit("ln_rend", M),
  "con imputados (D1)" = fit("ln_rend_mod", D_mod),
  "sin atipicos (D3)" = fit("ln_rend", M[M$atipico_rend == 0, ]),
  "sin influyentes (Cook > 4/n)" = fit("ln_rend", M[cook <= 4 / n, ]))
filas <- list()
for (nm in names(esp)) {
  ct <- coeftable(esp[[nm]])
  for (v in X) filas[[length(filas) + 1]] <- data.frame(especificacion = nm, variable = v, coef = ct[v, 1],
    ee = ct[v, 2], ic_inf = ct[v, 1] - 1.96 * ct[v, 2], ic_sup = ct[v, 1] + 1.96 * ct[v, 2], n = nobs(esp[[nm]]))
}
# regresión robusta (MM) sobre los datos sin efectos de municipio y año (doble demeaning). Con 120 dummies
# el estimador S no converge; quitar los efectos antes es la aproximación usual (exacta solo en MCO).
rob <- lmrob(as.formula(paste("ln_rend ~", paste(X, collapse = " + "))), data = dm, setting = "KS2014")
cr <- summary(rob)$coefficients
for (v in X) filas[[length(filas) + 1]] <- data.frame(especificacion = "robusta MM (D3)", variable = v,
  coef = cr[v, 1], ee = cr[v, 2], ic_inf = cr[v, 1] - 1.96 * cr[v, 2], ic_sup = cr[v, 1] + 1.96 * cr[v, 2], n = n)
# tipos de error estándar en el modelo base
for (vc in list(list("EE iid", "iid"), list("EE HC1 (hetero)", "hetero"), list("EE agrupado municipio", ~cvegeo),
                list("EE Driscoll-Kraay", DK(2) ~ anio))) {
  mm <- feols(ffe("ln_rend"), data = M, panel.id = ~cvegeo + anio, vcov = vc[[2]])
  ct <- coeftable(mm)
  for (v in X) filas[[length(filas) + 1]] <- data.frame(especificacion = vc[[1]], variable = v, coef = ct[v, 1],
    ee = ct[v, 2], ic_inf = ct[v, 1] - 1.96 * ct[v, 2], ic_sup = ct[v, 1] + 1.96 * ct[v, 2], n = nobs(mm))
}
sens <- do.call(rbind, filas)
write.csv(sens, file.path(out, "sensibilidad_coeficientes.csv"), row.names = FALSE)
signo <- tapply(sens$coef, sens$variable, function(z) all(z > 0) | all(z < 0))
sig_base <- with(sens[sens$especificacion == "base (observados)", ], setNames(ic_inf > 0 | ic_sup < 0, variable))
RES$sensibilidad <- list(signo_estable = as.list(signo), significativo_base_agrupado = as.list(sig_base),
                         ee_cociente_agrupado_vs_iid = as.list(r3(
                           sens$ee[sens$especificacion == "EE agrupado municipio"] /
                           sens$ee[sens$especificacion == "EE iid"])))
names(RES$sensibilidad$ee_cociente_agrupado_vs_iid) <- X

# ------------------------------------------------------------------ B. corte transversal
K <- read.csv(file.path(raiz, "data/processed/corte_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
B <- read.csv(file.path(out, "corte_bloques.csv"))
bloques <- list(estructural_social = B$variable[B$bloque %in% c("estructural", "social")],
                estructural = B$variable[B$bloque == "estructural"],
                social = B$variable[B$bloque == "social"],
                clima = B$variable[B$bloque == "clima"])
msa_tab <- list(); maha_tab <- list(); RES$corte <- list()
for (b in names(bloques)) {
  Z <- scale(K[, bloques[[b]]])
  # 1) pares casi idénticos (|r| > 0.95): se queda la primera de la lista
  R <- cor(Z); quita_dup <- character(0)
  for (i in seq_len(ncol(R) - 1)) for (j in (i + 1):ncol(R))
    if (abs(R[i, j]) > 0.95 && !(colnames(R)[i] %in% quita_dup)) quita_dup <- union(quita_dup, colnames(R)[j])
  v <- setdiff(colnames(Z), quita_dup)
  kmo0 <- KMO(cor(Z[, v]))
  # 2) se quita una por una la de menor MSA mientras sea < 0.5
  quita_msa <- character(0)
  repeat {
    k <- KMO(cor(Z[, v]))
    if (min(k$MSAi) >= 0.5) break
    peor <- names(which.min(k$MSAi)); quita_msa <- c(quita_msa, peor); v <- setdiff(v, peor)
  }
  k <- KMO(cor(Z[, v])); bart <- cortest.bartlett(cor(Z[, v]), n = nrow(Z))
  msa_tab[[b]] <- data.frame(bloque = b, variable = colnames(Z),
                             msa_inicial = ifelse(colnames(Z) %in% names(kmo0$MSAi), kmo0$MSAi[colnames(Z)], NA),
                             msa_final = ifelse(colnames(Z) %in% v, k$MSAi[colnames(Z)], NA),
                             quitada = ifelse(colnames(Z) %in% quita_dup, "casi idéntica",
                                              ifelse(colnames(Z) %in% quita_msa, "MSA < 0.5", "")))
  # 3) normalidad: univariada (Shapiro) y multivariada (Mardia, Henze-Zirkler)
  Zv <- as.data.frame(Z[, v])
  sw <- sapply(Zv, function(z) shapiro.test(z)$p.value)
  mar <- tryCatch(mvn(Zv, mvn_test = "mardia", descriptives = FALSE)$multivariate_normality, error = function(e) NULL)
  hz <- tryCatch(mvn(Zv, mvn_test = "hz", descriptives = FALSE)$multivariate_normality, error = function(e) NULL)
  # 4) Mahalanobis robusta (MCD, 75 % de los casos) con corte chi-cuadrada al 97.5 %
  mcd <- covMcd(Zv, alpha = 0.75)
  d2 <- mahalanobis(Zv, mcd$center, mcd$cov)
  corte_chi <- qchisq(0.975, length(v))
  maha_tab[[b]] <- data.frame(bloque = b, cvegeo = K$cvegeo, municipio = K$municipio, d2_robusta = d2,
                              d2_clasica = mahalanobis(Zv, colMeans(Zv), cov(Zv)), corte = corte_chi,
                              atipico = d2 > corte_chi)
  RES$corte[[b]] <- list(
    variables_iniciales = ncol(Z), casi_identicas = quita_dup, quitadas_msa = quita_msa, variables_finales = length(v),
    kmo_inicial = r3(kmo0$MSA), kmo_final = r3(k$MSA),
    bartlett = list(chi2 = r3(bart$chisq), gl = bart$df, p = signif(bart$p.value, 3)),
    vif_max = r3(max(diag(solve(cor(Z[, v]))))),
    shapiro_p_menor_0_05 = sum(sw < 0.05),
    mardia = if (is.null(mar)) NA else lapply(split(mar, seq_len(nrow(mar))), function(r) as.list(r)),
    henze_zirkler = if (is.null(hz)) NA else as.list(hz[1, ]),
    mahalanobis_atipicos = K$municipio[d2 > corte_chi], mahalanobis_n_atipicos = sum(d2 > corte_chi))
}
write.csv(do.call(rbind, msa_tab), file.path(out, "kmo_msa_por_variable.csv"), row.names = FALSE)
write.csv(do.call(rbind, maha_tab), file.path(out, "mahalanobis_robusta.csv"), row.names = FALSE)

writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "supuestos_resumen.json"), useBytes = TRUE)
cat("listo\n")
