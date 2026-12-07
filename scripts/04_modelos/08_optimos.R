# Puntos óptimos de altitud y clima para el rendimiento, y meses críticos (Fase 4, extra pedido por Arturo)
#
# 1. Óptimos ENTRE municipios (corte, 99 municipios): ln(rendimiento 2003-2025) = b0 + b1 x + b2 x² + factores
#    estructurales y sociales (est_F1-3, soc_F1-2; los de clima no, porque contienen a x). Si b2 < 0 hay un
#    máximo en x* = -b1 / (2 b2). IC por bootstrap de municipios (2,000 remuestras, percentiles); se reporta
#    la fracción de remuestras con b2 < 0 y con x* dentro del rango observado. Variables: altitud cafetalera,
#    temperatura media, Tmax media, Tmin media y lluvia anual.
#    Altitud y temperatura van casi juntas (factor "Altitud y frescura"), así que se estiman por separado.
# 2. Óptimo de temperatura DENTRO del municipio (panel, efectos de municipio y año, Driscoll-Kraay): términos
#    cuadráticos de los extremos de primavera (las variables con efecto estable en la etapa 4). IC de x* por el
#    método delta.
# 3. Meses críticos: ln(rendimiento) contra la Tmax y la lluvia de cada mes, de julio del año anterior a
#    diciembre del año de cosecha (18 meses, cubre floración, llenado del grano y cosecha), con efectos de
#    municipio y año y Driscoll-Kraay. p ajustadas por Holm. El SIAP no registra la fecha de siembra del café
#    (es perenne), así que no hay una "época de siembra" que estimar con estos datos; los meses críticos dicen
#    cuándo el calor o la lluvia pesan en el rendimiento y orientan el calendario de manejo.
#
# Salidas: outputs/fase4/optimos_*.csv, optimos_resumen.json, figuras fig_15 y fig_16.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/08_optimos.R (después de 01 y 07).

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(fixest); library(jsonlite) })
set.seed(20261205)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
r3 <- function(x) round(x, 3)
setFixest_notes(FALSE)
B_BOOT <- 2000
CONTROLES <- c("est_F1", "est_F2", "est_F3", "soc_F1", "soc_F2")

M <- read.csv(file.path(out, "consultas_municipios.csv"), colClasses = c(cvegeo = "character"), encoding = "UTF-8")
F <- read.csv(file.path(raiz, "data/processed/factores_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
D <- merge(M, F[, c("cvegeo", CONTROLES)], by = "cvegeo")
for (v in CONTROLES) D[[v]] <- as.numeric(scale(D[[v]]))
D$tmedia_anual <- (D$tmax_media_anual + D$tmin_media_anual) / 2
D$ln_rend <- log(D$rend_t_ha_2003_2025)

# ------------------------------------------------------------------ 1. óptimos entre municipios
XS <- c(geo_alt_cafe_media_m = "Altitud cafetalera (m)", tmedia_anual = "Temperatura media anual (°C)",
        tmax_media_anual = "Tmax media anual (°C)", tmin_media_anual = "Tmin media anual (°C)",
        ppt_anual = "Lluvia anual (mm)")
ajusta_q <- function(d, x) {
  d$x1 <- d[[x]]; d$x2 <- d[[x]]^2
  lm(as.formula(paste("ln_rend ~ x1 + x2 +", paste(CONTROLES, collapse = " + "))), data = d)
}
OPT <- do.call(rbind, lapply(names(XS), function(x) {
  m <- ajusta_q(D, x); b <- coef(m); ct <- summary(m)$coefficients
  xo <- -b[["x1"]] / (2 * b[["x2"]]); rg <- range(D[[x]])
  bs <- replicate(B_BOOT, { i <- sample(nrow(D), replace = TRUE); bb <- coef(ajusta_q(D[i, ], x))
    c(b2 = bb[["x2"]], xo = -bb[["x1"]] / (2 * bb[["x2"]])) })
  ok <- bs["b2", ] < 0
  # rendimiento predicho en el óptimo y en la mediana observada, con los controles en su media (0)
  pred <- function(v) exp(b[["(Intercept)"]] + b[["x1"]] * v + b[["x2"]] * v^2)
  dentro <- b[["x2"]] < 0 && xo >= rg[1] && xo <= rg[2]
  data.frame(variable = x, etiqueta = XS[[x]], b1 = b[["x1"]], b2 = b[["x2"]], p_b2 = ct["x2", 4],
             r2 = summary(m)$r.squared, optimo = if (b[["x2"]] < 0) xo else NA,
             ic_inf = if (any(ok)) quantile(bs["xo", ok], 0.025) else NA,
             ic_sup = if (any(ok)) quantile(bs["xo", ok], 0.975) else NA,
             frac_boot_maximo = mean(ok), frac_boot_dentro = mean(ok & bs["xo", ] >= rg[1] & bs["xo", ] <= rg[2]),
             min_obs = rg[1], mediana_obs = median(D[[x]]), max_obs = rg[2], optimo_dentro_del_rango = dentro,
             rend_en_optimo = if (dentro) pred(xo) else NA, rend_en_mediana = pred(median(D[[x]])), row.names = NULL)
}))
OPT$ganancia_pct <- 100 * (OPT$rend_en_optimo / OPT$rend_en_mediana - 1)
# curvas para la figura
CURV <- do.call(rbind, lapply(names(XS), function(x) {
  m <- ajusta_q(D, x); b <- coef(m); g <- seq(min(D[[x]]), max(D[[x]]), length.out = 100)
  data.frame(variable = x, x = g, rend = exp(b[["(Intercept)"]] + b[["x1"]] * g + b[["x2"]] * g^2))
}))
# rendimiento por franja de altitud (descriptivo, sin modelo)
D$franja_alt <- cut(D$geo_alt_cafe_media_m, c(300, 600, 900, 1200, 1500, 1800), dig.lab = 4, include.lowest = TRUE)
FRANJA <- do.call(rbind, lapply(split(D, D$franja_alt), function(d) data.frame(franja_m = d$franja_alt[1],
  municipios = nrow(d), rend_mediano = median(d$rend_t_ha_2003_2025),
  rend_ponderado = sum(d$prod_t_2003_2025) / sum(d$cosechada_ha_2003_2025), tmedia = median(d$tmedia_anual),
  ppt = median(d$ppt_anual), pct_produccion = 100 * sum(d$prod_t_2003_2025) / sum(D$prod_t_2003_2025))))

# ------------------------------------------------------------------ 2. óptimo dentro del municipio (panel)
P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
X <- c("ppt_anual", "tmax_media_anual", "tmin_media_anual", "ppt_prim", "tmax_max_prim", "tmin_min_prim")
PM <- P[!is.na(P$ln_rend) & complete.cases(P[, X]), ]
PM$tmax_max_prim2 <- PM$tmax_max_prim^2; PM$tmin_min_prim2 <- PM$tmin_min_prim^2
mq <- feols(as.formula(paste("ln_rend ~", paste(X, collapse = " + "), "+ tmax_max_prim2 + tmin_min_prim2 | cvegeo + anio")),
            data = PM, panel.id = ~cvegeo + anio, vcov = DK(2) ~ anio)
optimo_delta <- function(m, v) {
  b <- coef(m); V <- vcov(m); v2 <- paste0(v, "2")
  xo <- -b[[v]] / (2 * b[[v2]]); g <- c(-1 / (2 * b[[v2]]), b[[v]] / (2 * b[[v2]]^2))
  s <- sqrt(as.numeric(t(g) %*% V[c(v, v2), c(v, v2)] %*% g))
  data.frame(variable = v, b1 = b[[v]], b2 = b[[v2]], p_b2 = coeftable(m)[v2, 4],
             optimo = if (b[[v2]] < 0) xo else NA, ic_inf = if (b[[v2]] < 0) xo - 1.96 * s else NA,
             ic_sup = if (b[[v2]] < 0) xo + 1.96 * s else NA,
             min_obs = min(PM[[v]]), mediana_obs = median(PM[[v]]), max_obs = max(PM[[v]]),
             pct_obs_sobre_optimo = if (b[[v2]] < 0) 100 * mean(PM[[v]] > xo) else NA)
}
OPT_PANEL <- rbind(optimo_delta(mq, "tmax_max_prim"), optimo_delta(mq, "tmin_min_prim"))
OPT_PANEL$aic_cuadratico <- AIC(mq)
OPT_PANEL$aic_lineal <- AIC(feols(as.formula(paste("ln_rend ~", paste(X, collapse = " + "), "| cvegeo + anio")),
                                  data = PM, panel.id = ~cvegeo + anio))

# ------------------------------------------------------------------ 3. meses críticos
CM <- read.csv(file.path(raiz, "data/processed/clima_tc_municipio_mes.csv"), colClasses = c(cvegeo = "character"))
CM <- CM[CM$cvegeo %in% PM$cvegeo & CM$anio >= min(PM$anio) - 1, c("cvegeo", "anio", "mes", "tmax", "ppt")]
ancho <- function(d, sufijo) {
  w <- reshape(d, idvar = c("cvegeo", "anio"), timevar = "mes", direction = "wide")
  names(w) <- sub("^(tmax|ppt)\\.(\\d+)$", paste0("\\1_", sufijo, "\\2"), names(w)); w
}
W0 <- ancho(CM, "m")                                    # meses del año de cosecha
W1 <- ancho(CM[CM$mes >= 7, ], "a"); W1$anio <- W1$anio + 1   # julio a diciembre del año anterior
PMM <- merge(merge(PM[, c("cvegeo", "anio", "ln_rend")], W0, by = c("cvegeo", "anio")), W1, by = c("cvegeo", "anio"))
MESES <- c(paste0("a", 7:12), paste0("m", 1:12))
VT <- paste0("tmax_", MESES); VP <- paste0("ppt_", MESES)
for (v in VP) PMM[[v]] <- PMM[[v]] / 100
mm <- feols(as.formula(paste("ln_rend ~", paste(c(VT, VP), collapse = " + "), "| cvegeo + anio")),
            data = PMM, panel.id = ~cvegeo + anio, vcov = DK(2) ~ anio)
ct <- coeftable(mm)
NOM_MES <- c("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
etiq_mes <- function(m) ifelse(substr(m, 1, 1) == "a", paste(NOM_MES[as.integer(substring(m, 2))], "(año ant.)"),
                               NOM_MES[as.integer(substring(m, 2))])
fase_mes <- function(m) { k <- as.integer(substring(m, 2)); a <- substr(m, 1, 1) == "a"
  ifelse(a & k >= 10 | (!a & k <= 1), "cosecha anterior / reposo",
  ifelse(!a & k %in% 2:4, "floración", ifelse(!a & k %in% 5:9, "llenado del grano",
  ifelse(!a & k >= 10, "maduración y cosecha", "crecimiento vegetativo (año anterior)")))) }
MES <- data.frame(variable = c(VT, VP), clima = rep(c("Tmax (°C)", "Lluvia (100 mm)"), each = length(MESES)),
                  mes = rep(MESES, 2), etiqueta = etiq_mes(rep(MESES, 2)), fase = fase_mes(rep(MESES, 2)),
                  coef = ct[c(VT, VP), 1], ee = ct[c(VT, VP), 2], p = ct[c(VT, VP), 4], row.names = NULL)
MES$efecto_pct <- 100 * (exp(MES$coef) - 1)
MES$efecto_inf <- 100 * (exp(MES$coef - 1.96 * MES$ee) - 1); MES$efecto_sup <- 100 * (exp(MES$coef + 1.96 * MES$ee) - 1)
MES$p_holm <- p.adjust(MES$p, "holm")
# meses contiguos están correlacionados y sus coeficientes se compensan (signos alternos): se resume por
# fase del ciclo, sumando los coeficientes de sus meses (efecto de +1 °C o +100 mm en todos los meses de la fase)
FASES <- unique(MES$fase)
FASE <- do.call(rbind, lapply(unique(MES$clima), function(cl) do.call(rbind, lapply(FASES, function(fz) {
  v <- MES$variable[MES$clima == cl & MES$fase == fz]; e <- sum(coef(mm)[v])
  s <- sqrt(sum(vcov(mm)[v, v]))
  data.frame(clima = cl, fase = fz, meses = paste(MES$etiqueta[MES$variable %in% v], collapse = ", "),
             efecto_pct = 100 * (exp(e) - 1), efecto_inf = 100 * (exp(e - 1.96 * s) - 1),
             efecto_sup = 100 * (exp(e + 1.96 * s) - 1), p = 2 * pnorm(-abs(e / s)))
}))))
FASE$p_holm <- p.adjust(FASE$p, "holm")
sd_dentro <- apply(demean(as.matrix(PMM[, c(VT, VP)]), PMM[, c("cvegeo", "anio")]), 2, sd)
MES$sd_dentro <- sd_dentro[MES$variable]

# ------------------------------------------------------------------ salidas
wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(OPT, "optimos_corte.csv")
wcsv(FRANJA, "optimos_franjas_altitud.csv")
wcsv(OPT_PANEL, "optimos_panel.csv")
wcsv(MES, "optimos_meses_criticos.csv")
wcsv(FASE, "optimos_fases_ciclo.csv")
RES <- list(
  corte = lapply(split(OPT, OPT$variable), function(d) list(etiqueta = d$etiqueta, optimo = r3(d$optimo),
    ic95_boot = r3(c(d$ic_inf, d$ic_sup)), p_cuadratico = signif(d$p_b2, 3), frac_boot_maximo = r3(d$frac_boot_maximo),
    frac_boot_dentro = r3(d$frac_boot_dentro), rango_obs = r3(c(d$min_obs, d$max_obs)), dentro = d$optimo_dentro_del_rango,
    rend_optimo = r3(d$rend_en_optimo), rend_mediana = r3(d$rend_en_mediana), ganancia_pct = r3(d$ganancia_pct))),
  franjas_altitud = lapply(split(FRANJA, FRANJA$franja_m), function(d) lapply(d[, -1], r3)),
  panel = lapply(split(OPT_PANEL, OPT_PANEL$variable), function(d) list(optimo = r3(d$optimo), ic95 = r3(c(d$ic_inf, d$ic_sup)),
    p_cuadratico = signif(d$p_b2, 3), pct_obs_sobre_optimo = r3(d$pct_obs_sobre_optimo), rango_obs = r3(c(d$min_obs, d$max_obs)),
    delta_aic = r3(d$aic_cuadratico - d$aic_lineal))),
  meses = list(n = nobs(mm), significativos_holm = MES$variable[MES$p_holm < 0.05],
               significativos_sin_ajuste = MES$variable[MES$p < 0.05],
               tabla = lapply(split(MES[MES$p < 0.05, ], MES$variable[MES$p < 0.05]), function(d)
                 list(etiqueta = paste(d$clima, d$etiqueta), fase = d$fase, efecto_pct = r3(d$efecto_pct), p = signif(d$p, 3),
                      p_holm = signif(d$p_holm, 3)))),
  fases = lapply(split(FASE, paste(FASE$clima, FASE$fase)), function(d) list(meses = d$meses,
    efecto_pct = r3(c(d$efecto_pct, d$efecto_inf, d$efecto_sup)), p = signif(d$p, 3), p_holm = signif(d$p_holm, 3))),
  municipios_sobre_optimo_tmax = sum(D$tmax_media_anual > OPT$optimo[OPT$variable == "tmax_media_anual"]),
  nota = "El SIAP no registra la fecha de siembra del café (perenne): la época de siembra no se estima con estos datos.")
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "optimos_resumen.json"), useBytes = TRUE)

# ------------------------------------------------------------------ figuras
png(file.path(out, "figuras", "fig_15_optimos_corte.png"), width = 2400, height = 1300, res = 200)
par(mfrow = c(2, 3), mar = c(4.5, 4.5, 3, 1))
for (x in names(XS)) {
  o <- OPT[OPT$variable == x, ]; cv <- CURV[CURV$variable == x, ]
  plot(D[[x]], D$rend_t_ha_2003_2025, pch = 19, col = adjustcolor("grey40", 0.5), xlab = XS[[x]],
       ylab = "Rendimiento 2003-2025 (t/ha)", main = XS[[x]], cex.main = 0.95)
  lines(cv$x, cv$rend * exp(mean(log(D$rend_t_ha_2003_2025)) - mean(log(cv$rend))), col = "#1f4e79", lwd = 2)
  if (isTRUE(o$optimo_dentro_del_rango)) {
    rect(o$ic_inf, par("usr")[3], o$ic_sup, par("usr")[4], col = adjustcolor("#1f4e79", 0.12), border = NA)
    abline(v = o$optimo, col = "#c0504d", lwd = 2, lty = 2)
  }
}
plot.new(); legend("center", bty = "n", cex = 0.85, lwd = c(2, 2, 8), lty = c(1, 2, 1),
                   col = c("#1f4e79", "#c0504d", adjustcolor("#1f4e79", 0.12)),
                   legend = c("Curva cuadrática (controles en su media)", "Óptimo", "IC 95% del óptimo (bootstrap)"))
invisible(dev.off())

png(file.path(out, "figuras", "fig_16_meses_criticos.png"), width = 2400, height = 1100, res = 200)
par(mfrow = c(1, 2), mar = c(6.5, 4.5, 3, 1))
for (cl in unique(MES$clima)) {
  d <- MES[MES$clima == cl, ]; x <- seq_len(nrow(d))
  col <- ifelse(d$p_holm < 0.05, "#c0504d", ifelse(d$p < 0.05, "#e39b98", "grey55"))
  plot(x, d$efecto_pct, ylim = range(0, d$efecto_inf, d$efecto_sup), pch = 19, col = col, xaxt = "n", xlab = "",
       ylab = "% de cambio en el rendimiento", main = paste(cl, "de cada mes"), cex.main = 0.95)
  segments(x, d$efecto_inf, x, d$efecto_sup, col = col, lwd = 2); abline(h = 0, lty = 3, col = "grey40")
  abline(v = 6.5, col = "grey70"); axis(1, at = x, labels = d$etiqueta, las = 2, cex.axis = 0.7)
}
legend("topright", bty = "n", cex = 0.75, pch = 19, col = c("#c0504d", "#e39b98", "grey55"),
       legend = c("p Holm < 0.05", "p < 0.05 sin ajuste", "no significativo"))
invisible(dev.off())
cat("listo\n")
