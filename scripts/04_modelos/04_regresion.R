# Regresión del rendimiento con efectos fijos (Fase 4, etapa 4 del PRD)
#
# Lee data/processed/panel_modelado_municipio_anio.csv, tipologias_municipio.csv y factores_municipio.csv.
# Decisiones previas: ln(rendimiento) (F1), clima del mismo año con la ventana de primavera (D2),
# errores Driscoll-Kraay con 2 rezagos (F2), solo rendimientos observados en el modelo principal (D1).
#
#   M1  base: ln_rend ~ 6 variables de clima | municipio + año.
#   M2  umbrales (acción del PRD porque RESET falla): se agrega un término de bisagra max(x - c, 0)
#       (o max(c - x, 0) para el frío) en una rejilla de umbrales c. Se adopta solo si baja el AIC en 4 o más
#       (el umbral se busca, así que se pide más que el 2 de un parámetro), la bisagra es significativa con
#       Driscoll-Kraay, el umbral no está en el borde de la rejilla y RESET no empeora.
#   M3  roya (2013-2017, de año, absorbida por los efectos de año): interacción con la Tmin media y con
#       la tipología.
#   M4  clima x tipología: pendiente de cada variable de clima por tipología y prueba de Wald conjunta de
#       igualdad (la tipología sola la absorben los efectos de municipio).
#   M5  clima x factores (calor y lluvia de primavera por los 5 factores estructurales y sociales):
#       ¿la tecnificación o el contexto social amortiguan el clima? p ajustadas por Holm.
#   Modelo final (M1 o M2): diagnósticos de la tabla del PRD (RESET, Shapiro, Breusch-Pagan, Wooldridge,
#   VIF, Cook) y sensibilidad (errores, nivel, sin atípicos, sin influyentes, con imputados, robusta MM).
#
# Efecto en %: 100 (exp(b u) - 1), con u = 1 °C o 100 mm.
# Salidas: outputs/fase4/regresion_*.csv, regresion_resumen.json, figuras fig_07 y fig_08.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/04_regresion.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(fixest); library(lmtest); library(car); library(plm)
  library(robustbase); library(jsonlite) })
set.seed(20261204)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
dir.create(file.path(out, "figuras"), showWarnings = FALSE, recursive = TRUE)
r3 <- function(x) round(x, 3)
setFixest_notes(FALSE)

X <- c("ppt_anual", "tmax_media_anual", "tmin_media_anual", "ppt_prim", "tmax_max_prim", "tmin_min_prim")
ETIQ <- c(ppt_anual = "Lluvia anual (100 mm)", tmax_media_anual = "Tmax media anual (°C)",
          tmin_media_anual = "Tmin media anual (°C)", ppt_prim = "Lluvia de primavera (100 mm)",
          tmax_max_prim = "Tmax máxima de primavera (°C)", tmin_min_prim = "Tmin mínima de primavera (°C)")
VC <- DK(2) ~ anio
UMBRAL_AIC <- -4
BISAGRAS <- list(tmax_max_prim = "arriba", tmax_media_anual = "arriba", tmin_media_anual = "arriba",
                 tmin_min_prim = "abajo")
FAC_INT <- c("est_F1", "est_F2", "est_F3", "soc_F1", "soc_F2")
CLIMA_INT <- c("tmax_max_prim", "ppt_prim")

P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
T <- read.csv(file.path(raiz, "data/processed/tipologias_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
F <- read.csv(file.path(raiz, "data/processed/factores_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
NOM <- read.csv(file.path(out, "pca_factores_nombres.csv"), encoding = "UTF-8")
P <- merge(P, T[, c("cvegeo", "tipologia", "nombre_tipologia")], by = "cvegeo")
P <- merge(P, F[, c("cvegeo", FAC_INT)], by = "cvegeo")
for (v in FAC_INT) P[[v]] <- as.numeric(scale(P[[v]]))      # 1 = una desviación estándar entre municipios
P$tipologia <- factor(P$tipologia)
P <- P[order(P$cvegeo, P$anio), ]
M <- P[!is.na(P$ln_rend) & complete.cases(P[, X]), ]
M$rend <- exp(M$ln_rend)
NOM_T <- tapply(T$nombre_tipologia, T$tipologia, `[`, 1)

unidad <- function(v) ifelse(grepl("ppt", v), 100, 1)
fe <- function(rhs, y = "ln_rend", d = M, vc = VC, ...) {
  feols(as.formula(paste(y, "~", paste(rhs, collapse = " + "), "| cvegeo + anio")), data = d,
        panel.id = ~cvegeo + anio, vcov = vc, ...)
}
tidy <- function(m, modelo) {
  ct <- coeftable(m); v <- rownames(ct); u <- unidad(v)
  data.frame(modelo = modelo, variable = v, coef = ct[, 1], ee = ct[, 2], p = ct[, 4],
             ic_inf = ct[, 1] - 1.96 * ct[, 2], ic_sup = ct[, 1] + 1.96 * ct[, 2],
             efecto_pct = 100 * (exp(ct[, 1] * u) - 1),
             efecto_ic_inf = 100 * (exp((ct[, 1] - 1.96 * ct[, 2]) * u) - 1),
             efecto_ic_sup = 100 * (exp((ct[, 1] + 1.96 * ct[, 2]) * u) - 1),
             n = nobs(m), r2_dentro = unname(r2(m, "wr2")), aic = AIC(m), row.names = NULL)
}
bisagra <- function(x, c, dir) if (dir == "arriba") pmax(x - c, 0) else pmax(c - x, 0)
RES <- list(n = nrow(M), municipios = length(unique(M$cvegeo)), anios = range(M$anio))
COEF <- list()

# ------------------------------------------------------------------ M1 base
m1 <- fe(X)
COEF$m1 <- tidy(m1, "M1 base")

# ------------------------------------------------------------------ M2 umbrales
rejilla <- list()
for (v in names(BISAGRAS)) {
  cs <- seq(ceiling(quantile(M[[v]], 0.10) * 2) / 2, floor(quantile(M[[v]], 0.90) * 2) / 2, by = 0.5)
  for (c in cs) {
    M$h_tmp <- bisagra(M[[v]], c, BISAGRAS[[v]])
    m <- fe(c(X, "h_tmp"))
    rejilla[[length(rejilla) + 1]] <- data.frame(variable = v, direccion = BISAGRAS[[v]], umbral = c,
      casos_activos = sum(M$h_tmp > 0), coef_bisagra = coef(m)[["h_tmp"]], p_bisagra = pvalue(m)[["h_tmp"]],
      aic = AIC(m), delta_aic = AIC(m) - AIC(m1))
  }
}
REJ <- do.call(rbind, rejilla); M$h_tmp <- NULL
f_lm <- function(y, x) as.formula(paste(y, "~", paste(x, collapse = " + "), "+ factor(cvegeo) + factor(anio)"))
lm1 <- lm(f_lm("ln_rend", X), data = M)
reset_1 <- resettest(lm1, power = 2:3, type = "fitted")$p.value
# El mejor umbral de cada variable es candidato; se adopta (el de menor AIC) solo si cumple las cuatro
# condiciones: baja el AIC en 4 o más, la bisagra es significativa con Driscoll-Kraay, el umbral no está en
# el borde de la rejilla (si lo está, el óptimo real puede quedar fuera de los datos) y RESET no empeora.
CAND <- do.call(rbind, lapply(split(REJ, REJ$variable), function(d) {
  b <- d[which.min(d$delta_aic), ]
  M$h_tmp <- bisagra(M[[b$variable]], b$umbral, b$direccion)
  rp <- resettest(lm(f_lm("ln_rend", c(X, "h_tmp")), data = M), power = 2:3, type = "fitted")$p.value
  transform(b, borde = b$umbral %in% range(d$umbral), reset_p = rp,
            cumple_aic = b$delta_aic <= UMBRAL_AIC, cumple_p = b$p_bisagra < 0.05,
            cumple_reset = rp >= reset_1)
}))
CAND$adoptable <- with(CAND, cumple_aic & cumple_p & !borde & cumple_reset)
adopta <- any(CAND$adoptable)
mejor <- if (adopta) CAND[CAND$adoptable, ][which.min(CAND$delta_aic[CAND$adoptable]), ] else NULL
H <- character(0)
if (adopta) {
  H <- sprintf("h_%s_%s", mejor$variable, gsub(".", "p", mejor$umbral, fixed = TRUE))
  M[[H]] <- bisagra(M[[mejor$variable]], mejor$umbral, mejor$direccion)
  P[[H]] <- bisagra(P[[mejor$variable]], mejor$umbral, mejor$direccion)
  ETIQ[[H]] <- sprintf("%s %s de %s °C", ETIQ[[mejor$variable]], if (mejor$direccion == "arriba") "arriba" else "abajo",
                       mejor$umbral)
}
XF <- c(X, H)
mF <- fe(XF)
COEF$mF <- tidy(mF, if (adopta) "M2 final con umbral" else "M1 final (sin umbral)")
RES$umbrales <- list(
  candidatos = lapply(split(CAND, CAND$variable), function(b) list(
    umbral = b$umbral, direccion = b$direccion, delta_aic = r3(b$delta_aic), coef = r3(b$coef_bisagra),
    p_dk = signif(b$p_bisagra, 3), casos = b$casos_activos, borde = b$borde, reset_p = signif(b$reset_p, 3),
    adoptable = b$adoptable)),
  reset_p_base = signif(reset_1, 3), adoptado = adopta, termino = H,
  regla = sprintf("delta AIC <= %d, p DK < 0.05, fuera del borde de la rejilla y RESET no peor", UMBRAL_AIC))
if (adopta) {
  # pendiente total más allá del umbral
  b <- coef(mF); V <- vcov(mF); v <- mejor$variable
  s_dir <- if (mejor$direccion == "arriba") 1 else -1
  pend <- b[[v]] + s_dir * b[[H]]; ee <- sqrt(V[v, v] + V[H, H] + 2 * s_dir * V[v, H])
  RES$umbrales$pendiente_mas_alla = list(coef = r3(pend), ee = r3(ee), efecto_pct = r3(100 * (exp(pend) - 1)),
                                         ic_pct = r3(100 * (exp(pend + c(-1.96, 1.96) * ee) - 1)))
}

# ------------------------------------------------------------------ diagnósticos del modelo final
lmF <- lm(f_lm("ln_rend", XF), data = M)
pd <- pdata.frame(M, index = c("cvegeo", "anio"))
wool <- pwartest(as.formula(paste("ln_rend ~", paste(XF, collapse = " + "), "+ factor(anio)")), data = pd)
dm <- as.data.frame(demean(as.matrix(M[, c("ln_rend", XF)]), M[, c("cvegeo", "anio")]))
vif_x <- vif(lm(as.formula(paste("ln_rend ~", paste(XF, collapse = " + "))), data = dm))
e <- residuals(lmF); cook <- cooks.distance(lmF); n <- nrow(M)
RES$diagnosticos <- list(
  reset_p_base = signif(resettest(lm1, power = 2:3, type = "fitted")$p.value, 3),
  reset_p_final = signif(resettest(lmF, power = 2:3, type = "fitted")$p.value, 3),
  shapiro_p = signif(shapiro.test(e)$p.value, 3), asimetria = r3(psych::skew(e)), curtosis_exceso = r3(psych::kurtosi(e)),
  breusch_pagan_p = signif(bptest(lmF)$p.value, 3), wooldridge_p = signif(wool$p.value, 3),
  vif = as.list(r3(vif_x)), vif_max = r3(max(vif_x)), cook_mayor_4n = sum(cook > 4 / n), cook_max = r3(max(cook)),
  r2_dentro = r3(unname(r2(mF, "wr2"))), r2_total = r3(unname(r2(mF, "r2"))),
  wald_clima = list(stat = r3(wald(mF, keep = paste(XF, collapse = "|"), print = FALSE)$stat),
                    p = signif(wald(mF, keep = paste(XF, collapse = "|"), print = FALSE)$p, 3)))

# ------------------------------------------------------------------ sensibilidad del modelo final
D_mod <- P[!is.na(P$ln_rend_mod) & complete.cases(P[, XF]), ]
esp <- list(
  "Driscoll-Kraay (2) [principal]" = mF,
  "Driscoll-Kraay (1)" = fe(XF, vc = DK(1) ~ anio),
  "Driscoll-Kraay (3)" = fe(XF, vc = DK(3) ~ anio),
  "agrupado por municipio" = fe(XF, vc = ~cvegeo),
  "iid" = fe(XF, vc = "iid"),
  "sin atípicos (D3)" = fe(XF, d = M[M$atipico_rend == 0, ]),
  "sin influyentes (Cook > 4/n)" = fe(XF, d = M[cook <= 4 / n, ]),
  "con imputados (D1)" = fe(XF, y = "ln_rend_mod", d = D_mod))
SENS <- do.call(rbind, lapply(names(esp), function(k) tidy(esp[[k]], k)))
SENS <- SENS[SENS$variable %in% XF, ]
# nivel (F1): el efecto se pasa a % de la media del rendimiento para compararlo
mn <- fe(XF, y = "rend")
tn <- tidy(mn, "nivel (t/ha, F1)")
tn$efecto_pct <- 100 * tn$coef * unidad(tn$variable) / mean(M$rend)
tn$efecto_ic_inf <- 100 * tn$ic_inf * unidad(tn$variable) / mean(M$rend)
tn$efecto_ic_sup <- 100 * tn$ic_sup * unidad(tn$variable) / mean(M$rend)
# robusta MM sobre datos sin efectos de municipio y año (como en la Fase 3)
rob <- lmrob(as.formula(paste("ln_rend ~", paste(XF, collapse = " + "))), data = dm, setting = "KS2014")
cr <- summary(rob)$coefficients[XF, , drop = FALSE]; u <- unidad(XF)
tr <- data.frame(modelo = "robusta MM (D3)", variable = XF, coef = cr[, 1], ee = cr[, 2], p = cr[, 4],
                 ic_inf = cr[, 1] - 1.96 * cr[, 2], ic_sup = cr[, 1] + 1.96 * cr[, 2],
                 efecto_pct = 100 * (exp(cr[, 1] * u) - 1), efecto_ic_inf = 100 * (exp((cr[, 1] - 1.96 * cr[, 2]) * u) - 1),
                 efecto_ic_sup = 100 * (exp((cr[, 1] + 1.96 * cr[, 2]) * u) - 1), n = n, r2_dentro = NA, aic = NA,
                 row.names = NULL)
SENS <- rbind(SENS, tn[tn$variable %in% XF, ], tr)
SENS$significativo <- SENS$ic_inf > 0 | SENS$ic_sup < 0
est <- tapply(SENS$coef, SENS$variable, function(z) all(z > 0) | all(z < 0))
sig_n <- tapply(SENS$significativo, SENS$variable, sum)
RES$sensibilidad <- list(signo_estable = as.list(est[XF]), significativo_en = as.list(sig_n[XF]),
                         especificaciones = length(unique(SENS$modelo)))

# ------------------------------------------------------------------ M3 roya
M$roya <- M$roya_2013_2017
m3a <- fe(c(XF, "roya:tmin_media_anual"))
m3b <- fe(c(XF, "i(tipologia, roya, ref = 1)"))
COEF$m3a <- tidy(m3a, "M3a roya x Tmin media")
COEF$m3b <- tidy(m3b, "M3b roya x tipología")
RES$roya <- list(
  x_tmin = as.list(r3(unlist(COEF$m3a[grepl("roya", COEF$m3a$variable), c("coef", "ee", "p", "efecto_pct")]))),
  x_tipologia = lapply(split(COEF$m3b[grepl("roya", COEF$m3b$variable), ], COEF$m3b$variable[grepl("roya", COEF$m3b$variable)]),
                       function(d) list(efecto_pct = r3(d$efecto_pct), ic = r3(c(d$efecto_ic_inf, d$efecto_ic_sup)), p = signif(d$p, 3))),
  x_tipologia_wald_p = signif(wald(m3b, keep = "roya", print = FALSE)$p, 3),
  delta_aic = list(x_tmin = r3(AIC(m3a) - AIC(mF)), x_tipologia = r3(AIC(m3b) - AIC(mF))))

# ------------------------------------------------------------------ M4 clima x tipología
m4p <- fe(paste0("i(tipologia, ", XF, ")"))                    # pendiente por tipología
m4d <- fe(c(XF, paste0("i(tipologia, ", XF, ", ref = 1)")))     # diferencias contra la tipología 1
COEF$m4 <- tidy(m4p, "M4 pendientes por tipología")
w_conj <- wald(m4d, keep = "tipologia::", print = FALSE)
w_var <- sapply(XF, function(v) wald(m4d, keep = paste0("tipologia::[0-9]+:", v, "$"), print = FALSE)$p)
RES$tipologia <- list(
  nombres = as.list(NOM_T), wald_conjunta = list(stat = r3(w_conj$stat), p = signif(w_conj$p, 3)),
  wald_por_variable_p = as.list(signif(w_var, 3)), delta_aic = r3(AIC(m4d) - AIC(mF)))

# ------------------------------------------------------------------ M5 clima x factores
int <- as.vector(outer(CLIMA_INT, FAC_INT, paste, sep = ":"))
m5 <- fe(c(XF, int))
t5 <- tidy(m5, "M5 clima x factores")
t5$p_holm <- NA; k <- t5$variable %in% int; t5$p_holm[k] <- p.adjust(t5$p[k], "holm")
t5$factor_nombre <- NOM$nombre[match(sub(".*:", "", t5$variable), NOM$columna)]
COEF$m5 <- t5
RES$factores <- list(
  wald_conjunta_p = signif(wald(m5, keep = paste(gsub(":", ".", int), collapse = "|"), print = FALSE)$p, 3),
  delta_aic = r3(AIC(m5) - AIC(mF)),
  holm_menor_0_05 = t5$variable[k & t5$p_holm < 0.05],
  sin_ajuste_menor_0_05 = t5$variable[k & t5$p < 0.05])

# ------------------------------------------------------------------ M6 sin efectos de año y escenarios combinados
# Con efectos de año, las temperaturas medias solo varían ~0.1 °C dentro del municipio: un +1 °C es una
# extrapolación de ~10 desviaciones. M6 cambia los efectos de año por controles de año (roya, precio real de
# la arábica, tendencia lineal) para que entre también el calentamiento común; se reporta como alternativa.
M$lprecio <- log(M$mer_arabica_real2025_mxn_t); M$tend <- M$anio - min(M$anio)
m6 <- feols(as.formula(paste("ln_rend ~", paste(XF, collapse = " + "), "+ roya_2013_2017 + lprecio + tend | cvegeo")),
            data = M, panel.id = ~cvegeo + anio, vcov = VC)
COEF$m6 <- tidy(m6, "M6 sin efectos de año (controles de año)")
sd_dentro <- function(fes) apply(demean(as.matrix(M[, X]), M[, fes, drop = FALSE]), 2, sd)
SDW <- data.frame(variable = X, sd_dentro_mun_anio = sd_dentro(c("cvegeo", "anio")), sd_dentro_mun = sd_dentro("cvegeo"),
                  sd_entre_mun = sapply(X, function(v) sd(tapply(M[[v]], M$cvegeo, mean))))
TEMP <- c("tmax_media_anual", "tmin_media_anual", "tmax_max_prim", "tmin_min_prim")
escenario <- function(m, d) {
  b <- coef(m)[names(d)]; V <- vcov(m)[names(d), names(d)]
  e <- sum(d * b); s <- sqrt(as.vector(t(d) %*% V %*% d))
  r3(100 * (exp(e + c(0, -1.96, 1.96) * s) - 1))
}
ESC <- list("+1 °C (todas las temperaturas)" = setNames(rep(1, 4), TEMP),
            "+1 °C (solo extremos de primavera)" = setNames(c(1, 1), c("tmax_max_prim", "tmin_min_prim")),
            "-10 % de lluvia" = setNames(-0.1 * c(mean(M$ppt_anual), mean(M$ppt_prim)), c("ppt_anual", "ppt_prim")))
ESC_T <- do.call(rbind, lapply(names(ESC), function(k) do.call(rbind, lapply(list(list("final (efectos de año)", mF),
  list("M6 sin efectos de año", m6)), function(mm) { e <- escenario(mm[[2]], ESC[[k]])
    data.frame(escenario = k, modelo = mm[[1]], efecto_pct = e[1], ic_inf = e[2], ic_sup = e[3]) }))))
RES$escenarios_preliminares <- list(
  sd_temperatura = lapply(split(SDW, SDW$variable), function(d) as.list(r3(unlist(d[, -1])))),
  tabla = ESC_T, nota = "preliminar; la etapa 6 decide el modelo y la forma de aplicar los escenarios")

# ------------------------------------------------------------------ salida clave
clave <- COEF$mF[COEF$mF$variable %in% XF, c("variable", "coef", "ee", "p", "efecto_pct", "efecto_ic_inf", "efecto_ic_sup")]
clave$etiqueta <- ifelse(clave$variable %in% names(ETIQ), ETIQ[clave$variable], clave$variable)
clave$signo_estable <- est[clave$variable]; clave$significativo_en <- sig_n[clave$variable]
RES$salida_clave <- lapply(split(clave, clave$variable), function(d) list(
  etiqueta = d$etiqueta, efecto_pct = r3(d$efecto_pct), ic95 = r3(c(d$efecto_ic_inf, d$efecto_ic_sup)), p = signif(d$p, 3),
  signo_estable = d$signo_estable, significativo_en = d$significativo_en))

wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(do.call(rbind, lapply(COEF, function(d) d[, intersect(names(COEF$m1), names(d))])), "regresion_coeficientes.csv")
wcsv(COEF$m5, "regresion_interacciones_factores.csv")
wcsv(REJ, "regresion_umbrales.csv")
wcsv(CAND, "regresion_umbrales_candidatos.csv")
wcsv(SDW, "regresion_variacion_clima.csv")
wcsv(ESC_T, "regresion_escenarios_preliminares.csv")
wcsv(SENS, "regresion_sensibilidad.csv")
wcsv(clave, "regresion_salida_clave.csv")
# coeficientes y covarianza Driscoll-Kraay del modelo final, para los escenarios (etapa 6)
wcsv(data.frame(variable = names(coef(mF)), coef = coef(mF), vcov(mF), check.names = FALSE),
     "regresion_final_coef_vcov.csv")
wcsv(data.frame(variable = names(coef(m4p)), coef = coef(m4p), vcov(m4p), check.names = FALSE),
     "regresion_tipologia_coef_vcov.csv")
wcsv(data.frame(variable = names(coef(m6)), coef = coef(m6), vcov(m6), check.names = FALSE),
     "regresion_m6_coef_vcov.csv")
RES$modelo_final <- list(variables = XF, umbral = if (adopta) list(variable = mejor$variable, c = mejor$umbral,
                                                                    direccion = mejor$direccion) else "ninguno")
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "regresion_resumen.json"), useBytes = TRUE)

# ------------------------------------------------------------------ figuras
ORD <- c("Driscoll-Kraay (2) [principal]", "agrupado por municipio", "sin atípicos (D3)", "sin influyentes (Cook > 4/n)",
         "con imputados (D1)", "robusta MM (D3)", "nivel (t/ha, F1)")
COLS <- c("#1f4e79", "#6a8caf", "#c0504d", "#e39b98", "#2e7d32", "#8e6c8a", "#b8860b")
png(file.path(out, "figuras", "fig_07_regresion_sensibilidad.png"), width = 2400, height = 1300, res = 200)
par(mfrow = c(2, ceiling(length(XF) / 2)), mar = c(4, 1, 3, 1), oma = c(3.5, 0, 0, 0))
for (v in XF) {
  d <- SENS[SENS$variable == v, ]; d <- d[match(ORD, d$modelo), ]; d <- d[!is.na(d$modelo), ]
  y <- rev(seq_len(nrow(d)))
  plot(d$efecto_pct, y, xlim = range(0, d$efecto_ic_inf, d$efecto_ic_sup), pch = 19, col = COLS[match(d$modelo, ORD)],
       yaxt = "n", ylab = "", xlab = "% de cambio en el rendimiento", main = if (v %in% names(ETIQ)) ETIQ[[v]] else v,
       cex.main = 0.9)
  segments(d$efecto_ic_inf, y, d$efecto_ic_sup, y, col = COLS[match(d$modelo, ORD)], lwd = 2)
  abline(v = 0, lty = 3, col = "grey40")
}
par(fig = c(0, 1, 0, 1), oma = c(0, 0, 0, 0), mar = c(0, 0, 0, 0), new = TRUE)
plot(0, 0, type = "n", bty = "n", xaxt = "n", yaxt = "n", xlab = "", ylab = "")
legend("bottom", ncol = 4, bty = "n", cex = 0.85, col = COLS, pch = 19, lwd = 2, xpd = TRUE,
       legend = c("Errores Driscoll-Kraay (principal)", "Errores por municipio", "Sin atípicos", "Sin influyentes",
                  "Con imputados", "Regresión robusta MM", "Rendimiento en t/ha"))
invisible(dev.off())

tp <- COEF$m4
tp$tip <- as.integer(sub("tipologia::([0-9]+):.*", "\\1", tp$variable)); tp$var <- sub(".*:", "", tp$variable)
png(file.path(out, "figuras", "fig_08_regresion_pendientes_tipologia.png"), width = 2400, height = 1200, res = 200)
par(mfrow = c(2, ceiling(length(XF) / 2)), mar = c(4, 4, 3, 1))
for (v in XF) {
  d <- tp[tp$var == v, ]; d <- d[order(d$tip), ]
  plot(d$tip, d$efecto_pct, ylim = range(0, d$efecto_ic_inf, d$efecto_ic_sup), xlim = c(0.5, 3.5), pch = 19,
       col = c("#1f4e79", "#c0504d", "#2e7d32")[d$tip], xaxt = "n", xlab = "", ylab = "% por unidad",
       main = if (v %in% names(ETIQ)) ETIQ[[v]] else v, cex.main = 0.9)
  segments(d$tip, d$efecto_ic_inf, d$tip, d$efecto_ic_sup, col = c("#1f4e79", "#c0504d", "#2e7d32")[d$tip], lwd = 2)
  axis(1, at = 1:3, labels = c("Zona alta", "Tierra baja", "Sierra"), cex.axis = 0.8)
  abline(h = 0, lty = 3, col = "grey40")
  mtext(sprintf("Wald igualdad p = %.3f", w_var[[v]]), side = 3, line = 0.1, cex = 0.55)
}
invisible(dev.off())
cat("listo; umbral adoptado:", adopta, if (adopta) H else "", "\n")
