# Fase 4, extra G15 (parte 2b): modelos con el clima diario de ERA5-Land
#
# Lee data/processed/clima_diario_municipio_anio.csv (de 11_clima_diario.py) y el panel de modelado.
# Mismas reglas que la etapa 4: ln(rendimiento), solo rendimientos observados, efectos de municipio y año,
# Driscoll-Kraay con 2 rezagos. Todo se compara en la MISMA muestra (municipio-años con ERA5-Land).
#
# 1. Contraste con TerraClimate: sesgo y correlación de las variables que existen en las dos fuentes, en
#    niveles, dentro del municipio y dentro de municipio y año (la variación que usa el modelo).
# 2. Umbral dentro del municipio. Para cada ventana (año, floración mar-may, primavera 21 mar-20 jun) y cada
#    variable diaria (días con Tmax > 28 ... 34 °C, grados-día de calor arriba de 30, grados-día base 10):
#      "cambio": el modelo base con la variable diaria EN LUGAR de tmax_max_prim de TerraClimate;
#      "suma":   el modelo base MÁS la variable diaria (¿agrega algo a TerraClimate?).
#    Regla de adopción como en la etapa 4 (M2): baja el AIC en 4 o más contra el base, es significativa con
#    Driscoll-Kraay y el umbral no está en el borde de la rejilla.
# 2b. Réplica del efecto de la Tmax de primavera (el que mueve los escenarios) con la otra fuente: el modelo base
#    con la variable de primavera de TerraClimate o de ERA5-Land, y con todas las temperaturas de ERA5-Land.
#    Es una prueba de robustez: se reportan todas las versiones y no se elige ninguna por su resultado.
# 3. Óptimo de temperatura con ERA5-Land:
#    a) dentro del municipio (panel): término cuadrático de la temperatura media de cada ventana y de los
#       grados-día de floración, con la lluvia de control; IC del vértice por el método delta;
#    b) entre municipios (corte, como 08_optimos.R): ln(rendimiento 2003-2025) contra la media de ERA5-Land,
#       cuadrático, con los 5 factores de control y bootstrap de municipios. Se pone junto al óptimo de
#       TerraClimate de optimos_corte.csv.
#
# Salidas: outputs/fase4/g15_diario_*.csv, g15_diario_resumen.json y fig_19_clima_diario.png.
# Ejecutar desde la raíz, después de 11_clima_diario.py:
#   "C:/Program Files/R/R-4.6.2/bin/Rscript.exe" scripts/04_modelos/11b_clima_diario_modelos.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(fixest); library(jsonlite) })
set.seed(20261206)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
r3 <- function(x) round(x, 3)
setFixest_notes(FALSE)
VC <- DK(2) ~ anio
UMBRAL_AIC <- -4
B_BOOT <- 2000
U <- c(28, 29, 30, 31, 32, 33, 34)
VENT <- c(anual = "año completo", mam = "floración (mar-may)", prim = "primavera (21 mar-20 jun)")
X <- c("ppt_anual", "tmax_media_anual", "tmin_media_anual", "ppt_prim", "tmax_max_prim", "tmin_min_prim")
CONTROLES <- c("est_F1", "est_F2", "est_F3", "soc_F1", "soc_F2")
RES <- list()

P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
E <- read.csv(file.path(raiz, "data/processed/clima_diario_municipio_anio.csv"), colClasses = c(cvegeo = "character"))
VE <- setdiff(names(E), c("cvegeo", "anio"))
names(E)[-(1:2)] <- paste0("e_", VE)                    # e_ = ERA5-Land; sin prefijo = TerraClimate
D <- merge(P, E, by = c("cvegeo", "anio"))
M <- D[!is.na(D$ln_rend) & complete.cases(D[, c(X, paste0("e_", VE))]), ]
M <- M[order(M$cvegeo, M$anio), ]
RES$anios <- sort(unique(M$anio))
RES$n <- nrow(M); RES$municipios <- length(unique(M$cvegeo))
if (length(RES$anios) < 8) warning("Pocos años con ERA5-Land (", length(RES$anios), "): resultados preliminares")

fe <- function(rhs, d = M) feols(as.formula(paste("ln_rend ~", paste(rhs, collapse = " + "), "| cvegeo + anio")),
                                 data = d, panel.id = ~cvegeo + anio, vcov = VC)
dentro <- function(v, d = M) as.numeric(demean(as.matrix(d[, v, drop = FALSE]), d[, c("cvegeo", "anio")]))

# ------------------------------------------------------------------ 1. contraste con TerraClimate
PARES <- c(tmax_media_anual = "tmax_media_anual", tmin_media_anual = "tmin_media_anual",
           tmax_media_prim = "tmax_media_prim", tmax_max_prim = "tmax_max_prim",
           tmin_media_prim = "tmin_media_prim", tmin_min_prim = "tmin_min_prim",
           tmax_max_anual = "tmax_max_anual", tmin_min_anual = "tmin_min_anual",
           tmax_max_prim = "tmax_mesmax_prim", tmin_min_prim = "tmin_mesmin_prim")   # mismo cálculo en las dos fuentes
CT <- do.call(rbind, lapply(seq_along(PARES), function(i) {
  tc <- names(PARES)[i]; e <- paste0("e_", PARES[[i]]); d <- D[complete.cases(D[, c(tc, e)]), ]
  wm <- function(v) d[[v]] - ave(d[[v]], d$cvegeo)
  data.frame(variable = tc, variable_era5 = PARES[[i]], n = nrow(d), media_tc = mean(d[[tc]]), media_era5 = mean(d[[e]]),
             sesgo_era5_menos_tc = mean(d[[e]] - d[[tc]]), r_niveles = cor(d[[tc]], d[[e]]),
             r_dentro_municipio = cor(wm(tc), wm(e)),
             r_dentro_mun_anio = cor(dentro(tc, d), dentro(e, d)),
             de_dentro_tc = sd(dentro(tc, d)), de_dentro_era5 = sd(dentro(e, d)), row.names = NULL)
}))
CT$nota <- ifelse(grepl("_max_|_min_", CT$variable_era5),
                  "TerraClimate: extremo de medias mensuales; ERA5-Land: extremo de días (se espera sesgo)", "")
write.csv(CT, file.path(out, "g15_diario_contraste_tc.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ------------------------------------------------------------------ 2. umbrales dentro del municipio
m0 <- fe(X)
AIC0 <- AIC(m0)
RES$base <- list(aic = AIC0, coef_tmax_max_prim = coef(m0)[["tmax_max_prim"]],
                 efecto_pct_tmax_max_prim = 100 * (exp(coef(m0)[["tmax_max_prim"]]) - 1),
                 p_tmax_max_prim = coeftable(m0)["tmax_max_prim", 4])
VD <- c(paste0("dias_tmax", U), "gdc30", "gd10")
UM <- do.call(rbind, lapply(names(VENT), function(w) do.call(rbind, lapply(VD, function(v) {
  var <- paste0("e_", v, "_", w)
  sdw <- sd(dentro(var))
  do.call(rbind, lapply(c("cambio", "suma"), function(forma) {
    rhs <- if (forma == "cambio") c(setdiff(X, "tmax_max_prim"), var) else c(X, var)
    m <- tryCatch(fe(rhs), error = function(e) NULL)
    if (is.null(m) || !var %in% names(coef(m)) || sdw < 1e-6)
      return(data.frame(ventana = w, variable = v, forma = forma, coef = NA, ee = NA, p = NA, aic = NA,
                        d_aic = NA, efecto_pct_unidad = NA, efecto_pct_10 = NA, efecto_pct_1de = NA,
                        media = mean(M[[var]]), de_dentro = sdw, pct_obs_cero = 100 * mean(M[[var]] == 0)))
    ct <- coeftable(m)[var, ]; b <- ct[[1]]
    data.frame(ventana = w, variable = v, forma = forma, coef = b, ee = ct[[2]], p = ct[[4]], aic = AIC(m),
               d_aic = AIC(m) - AIC0, efecto_pct_unidad = 100 * (exp(b) - 1), efecto_pct_10 = 100 * (exp(10 * b) - 1),
               efecto_pct_1de = 100 * (exp(b * sdw) - 1), media = mean(M[[var]]), de_dentro = sdw,
               pct_obs_cero = 100 * mean(M[[var]] == 0))
  }))
}))))
UM$umbral_c <- suppressWarnings(as.numeric(sub("dias_tmax", "", UM$variable)))
UM$cumple_regla <- with(UM, !is.na(d_aic) & d_aic <= UMBRAL_AIC & p < 0.05 &
                          (is.na(umbral_c) | !umbral_c %in% range(U)))
write.csv(UM, file.path(out, "g15_diario_umbrales.csv"), row.names = FALSE, fileEncoding = "UTF-8")

mejor <- function(forma) {
  d <- UM[UM$forma == forma & !is.na(UM$aic), ]; d <- d[order(d$aic), ][1, ]
  list(ventana = d$ventana, variable = d$variable, d_aic = d$d_aic, p = d$p,
       efecto_pct_10 = d$efecto_pct_10, efecto_pct_1de = d$efecto_pct_1de, cumple_regla = d$cumple_regla)
}
RES$umbrales <- list(mejor_cambio = mejor("cambio"), mejor_suma = mejor("suma"),
                     cumplen_regla = UM[UM$cumple_regla, c("ventana", "variable", "forma", "d_aic", "p", "efecto_pct_10")])
# ¿en qué umbral cae el mejor AIC de cada ventana? (solo días con Tmax > c, forma "cambio")
RES$umbrales$mejor_c_por_ventana <- lapply(setNames(names(VENT), names(VENT)), function(w) {
  d <- UM[UM$forma == "cambio" & UM$ventana == w & !is.na(UM$umbral_c) & !is.na(UM$aic), ]
  if (!nrow(d)) return(NULL); d <- d[which.min(d$aic), ]
  list(umbral = d$umbral_c, d_aic = d$d_aic, p = d$p, en_el_borde = d$umbral_c %in% range(U))
})

# ------------------------------------------------------------------ 2b. réplica con la otra fuente
XE <- c("ppt_anual", "e_tmax_media_anual", "e_tmin_media_anual", "ppt_prim", "e_tmax_max_prim", "e_tmin_min_prim")
sin <- setdiff(X, "tmax_max_prim"); sinE <- setdiff(XE, "e_tmax_max_prim")
XM <- c("ppt_anual", "e_tmax_media_anual", "e_tmin_media_anual", "ppt_prim", "e_tmax_mesmax_prim", "e_tmin_mesmin_prim")
VERS <- list(
  list("Base: TerraClimate, mes más caluroso", X, "tmax_max_prim"),
  list("Solo se cambia la de primavera: ERA5-Land, mes más caluroso", c(sin, "e_tmax_mesmax_prim"), "e_tmax_mesmax_prim"),
  list("Todas las temperaturas de ERA5-Land, mes más caluroso (mismo modelo)", XM, "e_tmax_mesmax_prim"),
  list("TerraClimate, media de primavera", c(sin, "tmax_media_prim"), "tmax_media_prim"),
  list("Solo se cambia la de primavera: ERA5-Land, media", c(sin, "e_tmax_media_prim"), "e_tmax_media_prim"),
  list("Solo se cambia la de primavera: ERA5-Land, día más caluroso", c(sin, "e_tmax_max_prim"), "e_tmax_max_prim"),
  list("Todas las temperaturas de ERA5-Land, media", c(sinE, "e_tmax_media_prim"), "e_tmax_media_prim"),
  list("Todas las temperaturas de ERA5-Land, día más caluroso", XE, "e_tmax_max_prim"))
RP <- do.call(rbind, lapply(VERS, function(v) {
  m <- fe(v[[2]]); ct <- coeftable(m)[v[[3]], ]; b <- ct[[1]]; ci <- confint(m)[v[[3]], ]
  data.frame(version = v[[1]], variable = v[[3]], coef = b, ee = ct[[2]], p = ct[[4]], efecto_pct_1c = 100 * (exp(b) - 1),
             ic_inf = 100 * (exp(ci[[1]]) - 1), ic_sup = 100 * (exp(ci[[2]]) - 1), de_dentro = sd(dentro(v[[3]])),
             efecto_pct_1de = 100 * (exp(b * sd(dentro(v[[3]]))) - 1), d_aic = AIC(m) - AIC0, n = nobs(m), row.names = NULL)
}))
write.csv(RP, file.path(out, "g15_diario_replica_tmax.csv"), row.names = FALSE, fileEncoding = "UTF-8")
RES$replica_tmax <- RP

# ------------------------------------------------------------------ 3a. óptimo dentro del municipio
OQ <- c(e_tmedia_mam = "Temperatura media de floración (°C)", e_tmedia_prim = "Temperatura media de primavera (°C)",
        e_tmedia_anual = "Temperatura media anual (°C)", e_tmax_media_prim = "Tmax media de primavera (°C)",
        e_gd10_mam = "Grados-día de floración (°C·día)")
OPT_P <- do.call(rbind, lapply(names(OQ), function(v) {
  M$q2 <- M[[v]]^2
  m <- feols(as.formula(paste("ln_rend ~", v, "+ q2 + ppt_anual + ppt_prim | cvegeo + anio")),
             data = M, panel.id = ~cvegeo + anio, vcov = VC)
  b <- coef(m); V <- vcov(m); xo <- -b[[v]] / (2 * b[["q2"]])
  g <- c(-1 / (2 * b[["q2"]]), b[[v]] / (2 * b[["q2"]]^2))
  s <- sqrt(as.numeric(t(g) %*% V[c(v, "q2"), c(v, "q2")] %*% g)); mx <- b[["q2"]] < 0
  data.frame(enfoque = "dentro del municipio (panel)", variable = sub("^e_", "", v), etiqueta = OQ[[v]],
             b1 = b[[v]], b2 = b[["q2"]], p_b2 = coeftable(m)["q2", 4],
             optimo = if (mx) xo else NA, ic_inf = if (mx) xo - 1.96 * s else NA, ic_sup = if (mx) xo + 1.96 * s else NA,
             frac_boot_maximo = NA, min_obs = min(M[[v]]), mediana_obs = median(M[[v]]), max_obs = max(M[[v]]),
             de_dentro = sd(dentro(v)), pct_obs_sobre_optimo = if (mx) 100 * mean(M[[v]] > xo) else NA,
             optimo_terraclimate = NA, row.names = NULL)
}))

# ------------------------------------------------------------------ 3b. óptimo entre municipios
C <- read.csv(file.path(out, "consultas_municipios.csv"), colClasses = c(cvegeo = "character"), encoding = "UTF-8")
F <- read.csv(file.path(raiz, "data/processed/factores_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
EM <- aggregate(E[, c("e_tmedia_anual", "e_tmax_media_anual", "e_tmin_media_anual", "e_tmedia_mam",
                      "e_dias_tmax30_anual", "e_gdc30_prim")], by = list(cvegeo = E$cvegeo), FUN = mean)
DC <- merge(merge(C[, c("cvegeo", "rend_t_ha_2003_2025")], F[, c("cvegeo", CONTROLES)], by = "cvegeo"), EM, by = "cvegeo")
for (v in CONTROLES) DC[[v]] <- as.numeric(scale(DC[[v]]))
DC$ln_rend <- log(DC$rend_t_ha_2003_2025)
OTC <- tryCatch(read.csv(file.path(out, "optimos_corte.csv"), encoding = "UTF-8"), error = function(e) NULL)
OC <- c(e_tmedia_anual = "Temperatura media anual (°C)", e_tmax_media_anual = "Tmax media anual (°C)",
        e_tmin_media_anual = "Tmin media anual (°C)", e_tmedia_mam = "Temperatura media de floración (°C)")
ajusta_q <- function(d, x) { d$x1 <- d[[x]]; d$x2 <- d[[x]]^2
  lm(as.formula(paste("ln_rend ~ x1 + x2 +", paste(CONTROLES, collapse = " + "))), data = d) }
OPT_C <- do.call(rbind, lapply(names(OC), function(x) {
  m <- ajusta_q(DC, x); b <- coef(m); xo <- -b[["x1"]] / (2 * b[["x2"]])
  bs <- replicate(B_BOOT, { i <- sample(nrow(DC), replace = TRUE); bb <- coef(ajusta_q(DC[i, ], x))
    c(b2 = bb[["x2"]], xo = -bb[["x1"]] / (2 * bb[["x2"]])) })
  ok <- bs["b2", ] < 0; mx <- b[["x2"]] < 0; tcv <- sub("^e_", "", x)
  otc <- if (!is.null(OTC) && tcv %in% OTC$variable) OTC$optimo[OTC$variable == tcv] else NA
  data.frame(enfoque = "entre municipios (corte)", variable = tcv, etiqueta = OC[[x]], b1 = b[["x1"]], b2 = b[["x2"]],
             p_b2 = summary(m)$coefficients["x2", 4], optimo = if (mx) xo else NA,
             ic_inf = if (any(ok)) quantile(bs["xo", ok], 0.025) else NA,
             ic_sup = if (any(ok)) quantile(bs["xo", ok], 0.975) else NA, frac_boot_maximo = mean(ok),
             min_obs = min(DC[[x]]), mediana_obs = median(DC[[x]]), max_obs = max(DC[[x]]), de_dentro = NA,
             pct_obs_sobre_optimo = if (mx) 100 * mean(DC[[x]] > xo) else NA, optimo_terraclimate = otc,
             row.names = NULL)
}))
OPT <- rbind(OPT_P, OPT_C)
write.csv(OPT, file.path(out, "g15_diario_optimos.csv"), row.names = FALSE, fileEncoding = "UTF-8")
RES$optimos <- OPT[, c("enfoque", "variable", "optimo", "ic_inf", "ic_sup", "p_b2", "pct_obs_sobre_optimo",
                       "optimo_terraclimate")]
# relación descriptiva entre municipios: días > 30 °C y rendimiento (sin controles)
RES$corte_spearman <- list(dias_tmax30_anual = cor(DC$e_dias_tmax30_anual, DC$ln_rend, method = "spearman"),
                           gdc30_prim = cor(DC$e_gdc30_prim, DC$ln_rend, method = "spearman"))

# ------------------------------------------------------------------ figura
png(file.path(out, "figuras", "fig_19_clima_diario.png"), width = 2400, height = 1100, res = 200)
par(mfrow = c(1, 3), mar = c(4.5, 4.5, 3, 1))
cols <- c(anual = "#7f7f7f", mam = "#d62728", prim = "#1f77b4")
d <- UM[UM$forma == "cambio" & !is.na(UM$umbral_c), ]
plot(NA, xlim = range(U), ylim = range(c(d$efecto_pct_10, 0), na.rm = TRUE), xlab = "Umbral de Tmax (°C)",
     ylab = "Cambio del rendimiento por 10 días más (%)", main = "Días arriba del umbral")
abline(h = 0, lty = 3)
for (w in names(VENT)) { s <- d[d$ventana == w, ]; lines(s$umbral_c, s$efecto_pct_10, col = cols[w], lwd = 2, type = "b",
  pch = ifelse(s$p < 0.05, 19, 1)) }
legend("topleft", legend = VENT, col = cols, lwd = 2, bty = "n", cex = 0.85)
plot(NA, xlim = range(U), ylim = range(c(d$d_aic, 0, UMBRAL_AIC), na.rm = TRUE), xlab = "Umbral de Tmax (°C)",
     ylab = "AIC contra el modelo base", main = "En lugar de Tmax máx. de primavera (TC)")
abline(h = c(0, UMBRAL_AIC), lty = c(3, 2))
for (w in names(VENT)) { s <- d[d$ventana == w, ]; lines(s$umbral_c, s$d_aic, col = cols[w], lwd = 2, type = "b", pch = 19) }
i <- complete.cases(D[, c("tmax_max_prim", "e_tmax_max_prim")])
plot(D$tmax_max_prim[i], D$e_tmax_max_prim[i], pch = 16, cex = 0.4, col = "#00000040",
     xlab = "TerraClimate: Tmax máx. de primavera (°C)", ylab = "ERA5-Land: Tmax del día más caluroso (°C)",
     main = "Contraste de fuentes")
abline(0, 1, lty = 2)
invisible(dev.off())

RES$generado <- format(Sys.Date())
write_json(RES, file.path(out, "g15_diario_resumen.json"), auto_unbox = TRUE, pretty = TRUE, digits = 4, na = "null")
cat("Muestra:", RES$n, "municipio-años,", RES$municipios, "municipios, años", paste(range(RES$anios), collapse = "-"), "\n")
cat("Mejor 'cambio':", unlist(RES$umbrales$mejor_cambio), "\n")
cat("Mejor 'suma':  ", unlist(RES$umbrales$mejor_suma), "\n")
print(CT[, c("variable", "variable_era5", "sesgo_era5_menos_tc", "r_niveles", "r_dentro_mun_anio")], digits = 3)
print(OPT[, c("enfoque", "variable", "optimo", "ic_inf", "ic_sup", "p_b2", "optimo_terraclimate")], digits = 3)
print(RP[, c("version", "efecto_pct_1c", "ic_inf", "ic_sup", "p", "efecto_pct_1de", "d_aic")], digits = 3)
