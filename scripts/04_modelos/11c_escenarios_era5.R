# Fase 4, extra G15 (parte 2c): sensibilidad de los escenarios a la fuente de temperatura (decisión G20)
#
# La línea 1 del presupuesto (pérdida crónica, 06_escenarios.R) usa las temperaturas de TerraClimate. Aquí se
# vuelven a ajustar los dos modelos de los escenarios con las temperaturas de ERA5-Land y el mismo cálculo:
#   A  efectos de municipio y año; se calientan los extremos de primavera (mes más caluroso y mes más frío).
#   B  M6: efectos de municipio, con roya, precio real y tendencia; se calientan las cuatro temperaturas.
# La lluvia sigue siendo la de TerraClimate (no se descargó la de ERA5-Land). Escenarios, base 2019-2025, tasa,
# intervalos (método delta, Driscoll-Kraay) y techo son los de 06_escenarios.R, que sigue siendo la estimación
# principal. No cambia ninguna de sus salidas.
# Comprobación: con TerraClimate este script tiene que reproducir escenarios_agregados.csv; si no, se detiene.
# La línea 2 (mala cosecha) no se repite: con el clima actual no depende de la temperatura.
#
# Va aparte y no dentro de 06 porque 11_clima_diario.py usa salidas de 07, que a su vez usa las de 06.
# Salidas: outputs/fase4/escenarios_era5_*.csv, escenarios_era5_resumen.json y fig_20_escenarios_fuente.png.
# Ejecutar desde la raíz, después de 06, 11 y 11b:
#   "C:/Program Files/R/R-4.6.2/bin/Rscript.exe" scripts/04_modelos/11c_escenarios_era5.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(fixest); library(jsonlite) })
raiz <- normalizePath("."); out <- file.path(raiz, "outputs", "fase4")
setFixest_notes(FALSE)
VC <- DK(2) ~ anio; Z <- qnorm(0.975); TASA <- 0.10
FA <- sapply(c(a5 = 5, a10 = 10), function(h) sum((1 + TASA)^-seq_len(h)))
ESC <- data.frame(escenario = c("+1 °C", "+2 °C", "-10 % de lluvia", "+1 °C y -10 % de lluvia", "+2 °C y -10 % de lluvia"),
                  dT = c(1, 2, 0, 1, 2), dLluvia = c(0, 0, -0.1, -0.1, -0.1))
LLUVIA <- c("ppt_anual", "ppt_prim")
FUENTES <- list(   # medias anuales (tmax, tmin) y extremos de primavera (mes más caluroso, mes más frío)
  "TerraClimate" = list(med = c("tmax_media_anual", "tmin_media_anual"), ext = c("tmax_max_prim", "tmin_min_prim")),
  "ERA5-Land" = list(med = c("e_tmax_media_anual", "e_tmin_media_anual"), ext = c("e_tmax_mesmax_prim", "e_tmin_mesmin_prim")))

P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
E <- read.csv(file.path(raiz, "data/processed/clima_diario_municipio_anio.csv"), colClasses = c(cvegeo = "character"))
names(E)[-(1:2)] <- paste0("e_", names(E)[-(1:2)])
base <- read.csv(file.path(out, "escenarios_base_municipio.csv"), colClasses = c(cvegeo = "character"), encoding = "UTF-8")
D0 <- merge(P, E, by = c("cvegeo", "anio"))
M <- D0[!is.na(D0$ln_rend) & complete.cases(D0[, c(LLUVIA, unlist(FUENTES))]), ]
M <- M[order(M$cvegeo, M$anio), ]
M$lprecio <- log(M$mer_arabica_real2025_mxn_t); M$tend <- M$anio - min(M$anio)

AGR <- list(); COEF <- list()
for (f in names(FUENTES)) for (k in c("A", "B")) {
  te <- FUENTES[[f]]; X <- c(LLUVIA, te$med, te$ext)
  rhs <- paste(X, collapse = " + ")
  fo <- if (k == "A") paste("ln_rend ~", rhs, "| cvegeo + anio") else
    paste("ln_rend ~", rhs, "+ roya_2013_2017 + lprecio + tend | cvegeo")
  m <- feols(as.formula(fo), data = M, panel.id = ~cvegeo + anio, vcov = VC)
  ct <- coeftable(m)[X, ]
  COEF[[paste(f, k)]] <- data.frame(fuente = f, variante = k, variable = X, coef = ct[, 1], ee = ct[, 2], p = ct[, 4],
                                    n = nobs(m), aic = AIC(m), row.names = NULL)
  temp <- if (k == "A") te$ext else c(te$med, te$ext)
  vars <- c(temp, LLUVIA); b <- coef(m)[vars]; V <- vcov(m)[vars, vars]
  for (j in seq_len(nrow(ESC))) {
    D <- matrix(0, nrow(base), length(vars), dimnames = list(NULL, vars)); D[, temp] <- ESC$dT[j]
    D[, "ppt_anual"] <- ESC$dLluvia[j] * base$ppt_anual_normal; D[, "ppt_prim"] <- ESC$dLluvia[j] * base$ppt_prim_normal
    e <- as.numeric(D %*% b)
    for (gn in c("Veracruz", paste0("tipologia_", 1:3))) {
      i <- if (gn == "Veracruz") rep(TRUE, nrow(base)) else base$tipologia == sub("tipologia_", "", gn)
      ag <- function(W) { pto <- sum(W * (exp(e[i]) - 1)); g <- colSums(W * exp(e[i]) * D[i, , drop = FALSE])
        s <- sqrt(as.numeric(t(g) %*% V %*% g)); c(pto, pto - Z * s, pto + Z * s) }
      t_ <- ag(base$prod_t[i]); m_ <- ag(base$valor_mxn[i]); pt <- 100 * t_ / sum(base$prod_t[i])
      perd <- max(0, -m_[1])
      AGR[[length(AGR) + 1]] <- data.frame(fuente = f, variante = k, escenario = ESC$escenario[j], unidad = gn,
        cambio_pct = pt[1], pct_inf = pt[2], pct_sup = pt[3], cambio_t = t_[1], t_inf = t_[2], t_sup = t_[3],
        cambio_mxn = m_[1], mxn_inf = m_[2], mxn_sup = m_[3], perdida_anual_mxn = perd,
        techo_5 = perd * FA[["a5"]], techo_10 = perd * FA[["a10"]], techo_10_ha = perd * FA[["a10"]] / sum(base$cosechada_ha[i]))
    }
  }
}
AGR <- do.call(rbind, AGR); COEF <- do.call(rbind, COEF); rownames(COEF) <- NULL

# ------------------------------------------------------------------ comprobación contra 06_escenarios.R
ref <- read.csv(file.path(out, "escenarios_agregados.csv"), encoding = "UTF-8")
cmp <- merge(AGR[AGR$fuente == "TerraClimate", ], ref, by = c("variante", "escenario", "unidad"), suffixes = c("", "_06"))
dif <- sapply(c("cambio_pct", "pct_inf", "pct_sup", "cambio_mxn"), function(v) max(abs(cmp[[v]] - cmp[[paste0(v, "_06")]]) /
                                                                                     pmax(1, abs(cmp[[paste0(v, "_06")]]))))
cat("Diferencia relativa máxima contra 06:", format(max(dif), digits = 3), "en", nrow(cmp), "filas\n")
stopifnot(nrow(cmp) == nrow(ref), max(dif) < 1e-6)

wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(AGR, "escenarios_era5_agregados.csv"); wcsv(COEF, "escenarios_era5_coeficientes.csv")
v <- AGR[AGR$unidad == "Veracruz", ]
RES <- list(n = nrow(M), dif_relativa_max_contra_06 = max(dif), factor_anualidad = as.list(round(FA, 3)),
            veracruz = lapply(split(v, v$escenario), function(d) lapply(split(d, paste(d$fuente, d$variante)), function(x)
              list(pct = round(c(x$cambio_pct, x$pct_inf, x$pct_sup), 2), perdida_anual_mill = round(x$perdida_anual_mxn / 1e6, 1),
                   techo_10_mill = round(x$techo_10 / 1e6, 1), techo_10_ha = round(x$techo_10_ha)))),
            generado = format(Sys.Date()))
write_json(RES, file.path(out, "escenarios_era5_resumen.json"), auto_unbox = TRUE, pretty = TRUE, digits = NA)

# ------------------------------------------------------------------ figura
png(file.path(out, "figuras", "fig_20_escenarios_fuente.png"), width = 2000, height = 1100, res = 200)
par(mar = c(6.5, 11, 3, 1))
es <- ESC$escenario; y <- rev(seq_along(es)) * 1.2
plot(NA, xlim = range(0, v$pct_inf, v$pct_sup), ylim = c(0.6, max(y) + 0.6), yaxt = "n", ylab = "",
     xlab = "% de cambio en la producción (IC 95 %)", main = "Veracruz: escenarios según la fuente de temperatura")
axis(2, at = y, labels = es, las = 1, cex.axis = 0.85); abline(v = 0, lty = 3, col = "grey40")
st <- data.frame(f = rep(names(FUENTES), 2), k = rep(c("A", "B"), each = 2), off = c(0.36, 0.12, -0.12, -0.36),
                 col = c("#1f4e79", "#1f4e79", "#c0504d", "#c0504d"), pch = c(19, 1, 19, 1), lty = c(1, 2, 1, 2))
for (q in seq_len(nrow(st))) { d <- v[v$fuente == st$f[q] & v$variante == st$k[q], ]; yy <- y[match(d$escenario, es)] + st$off[q]
  segments(d$pct_inf, yy, d$pct_sup, yy, col = st$col[q], lwd = 2, lty = st$lty[q])
  points(d$cambio_pct, yy, col = st$col[q], pch = st$pch[q], lwd = 2) }
legend("bottom", inset = c(0, -0.36), xpd = TRUE, ncol = 4, bty = "n", cex = 0.8, col = st$col, pch = st$pch, lty = st$lty, lwd = 2,
       legend = paste0(st$k, ": ", st$f))
invisible(dev.off())
print(cbind(v[, 1:3], round(v[, c("cambio_pct", "pct_inf", "pct_sup")], 1), round(v[, c("cambio_t")]),
            round(v[, c("perdida_anual_mxn", "techo_10")] / 1e6), ha = round(v$techo_10_ha)), row.names = FALSE)
print(cbind(COEF[, 1:3], round(COEF[, 4:6], 4), aic = round(COEF$aic, 1)), row.names = FALSE)
