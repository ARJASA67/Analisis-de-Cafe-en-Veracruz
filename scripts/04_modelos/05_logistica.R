# Regresión logística de la mala cosecha (Fase 4, etapa 5 del PRD)
#
# Respuesta: mala_15 (rendimiento observado al menos 15 % debajo del promedio de sus 5 años previos; D5).
# Muestra: 2006-2025 con la respuesta definida. Entrenamiento hasta 2018, prueba de 2019 en adelante (PRD).
#
# Predictores (las anomalías y la media de referencia se calculan solo con los años de entrenamiento):
#   clima: anomalía contra la media 2003-2018 del municipio (°C y 100 mm);
#   eventos: declaratoria por ciclón del año y del anterior, declaratoria de desastre del año anterior;
#   dinámica: rendimiento del año anterior entre su base (alternancia) y base móvil entre la media del
#             municipio (si la base está alta, es más fácil caer 15 % debajo); se miden en décimas;
#   estructura: factores de la etapa 1 (L1) o tipología (L2).
#   L1 explicativo: 6 variables de clima, eventos del año y del anterior, roya, dinámica y 8 factores.
#   L2 alerta temprana: solo lo que se conoce al cierre de la primavera (20 de junio): clima de primavera,
#      eventos del año anterior, dinámica y tipología.
#   Se reportan L2 y L3 (decisión de Arturo) y se comparan: DeLong pareado y coincidencia del top 10 anual.
#   L3 alerta solo con dinámica: rendimiento del año anterior sobre su base, base relativa y mala cosecha
#      del año anterior (se agregó al ver que el clima de primavera no se sostiene fuera de muestra).
# Validación: AUC con IC (DeLong), Brier, calibración (intercepto y pendiente), Hosmer-Lemeshow (10 grupos),
# umbral de Youden del entrenamiento aplicado a la prueba, y referencias: la tasa histórica del municipio y
# la persistencia (mala el año anterior). Complemento: ventana creciente (para cada año desde 2010 se entrena
# con los años previos y se predice ese año), que es como funcionaría una alerta.
# Sensibilidad de L2: umbrales de 10 % y 20 % y base fija 2006-2013 (D5).
# Errores estándar agrupados por municipio. Razones de momios con IC 95 %.
#
# Salidas: outputs/fase4/logistica_*.csv, logistica_resumen.json, figuras fig_09 a fig_11.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/05_logistica.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(pROC); library(ResourceSelection); library(sandwich); library(lmtest)
  library(jsonlite) })
set.seed(20261204)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
dir.create(file.path(out, "figuras"), showWarnings = FALSE, recursive = TRUE)
r3 <- function(x) round(x, 3)
FIN_ENTRENA <- 2018
INICIO_VENTANA <- 2010

P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
T <- read.csv(file.path(raiz, "data/processed/tipologias_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
F <- read.csv(file.path(raiz, "data/processed/factores_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
NOM <- read.csv(file.path(out, "pca_factores_nombres.csv"), encoding = "UTF-8")
FAC <- NOM$columna
P <- merge(P, T[, c("cvegeo", "tipologia")], by = "cvegeo")
P <- merge(P, F[, c("cvegeo", FAC)], by = "cvegeo")
P <- P[order(P$cvegeo, P$anio), ]
P$tipologia <- factor(P$tipologia)

# ------------------------------------------------------------------ predictores
CLIMA <- c("ppt_anual", "tmax_media_anual", "tmin_media_anual", "ppt_prim", "tmax_max_prim", "tmin_min_prim")
ent <- P$anio <= FIN_ENTRENA
for (v in CLIMA) {
  ref <- tapply(P[[v]][ent], P$cvegeo[ent], mean)
  a <- P[[v]] - ref[P$cvegeo]
  P[[paste0("an_", v)]] <- if (grepl("ppt", v)) a / 100 else a
}
lag1 <- function(x) { y <- c(NA, head(x, -1)); y[c(TRUE, diff(P$anio) != 1 | head(P$cvegeo, -1) != tail(P$cvegeo, -1))] <- NA; y }
P$rel_ant <- 10 * (lag1(P$rendimiento_t_ha / P$base_movil5) - 1)        # décimas sobre (o bajo) la base
media_ent <- tapply(P$rendimiento_t_ha[ent], P$cvegeo[ent], mean, na.rm = TRUE)
P$base_rel <- 10 * (P$base_movil5 / media_ent[P$cvegeo] - 1)
P$mala_ant <- lag1(P$mala_15)
for (v in FAC) P[[v]] <- as.numeric(scale(P[[v]]))

AN <- paste0("an_", CLIMA)
AN_PRIM <- paste0("an_", c("ppt_prim", "tmax_max_prim", "tmin_min_prim"))
DIN <- c("rel_ant", "base_rel")
X1 <- c(AN, "decl_ciclon", "decl_ciclon_ant", "decl_desastre_ant", "roya_2013_2017", DIN, FAC)
X2 <- c(AN_PRIM, "decl_ciclon_ant", "decl_desastre_ant", DIN, "tipologia")
X3 <- c(DIN, "mala_ant")
ETIQ <- c(an_ppt_anual = "Lluvia anual (anomalía, 100 mm)", an_tmax_media_anual = "Tmax media (anomalía, °C)",
          an_tmin_media_anual = "Tmin media (anomalía, °C)", an_ppt_prim = "Lluvia de primavera (anomalía, 100 mm)",
          an_tmax_max_prim = "Tmax máx. de primavera (anomalía, °C)", an_tmin_min_prim = "Tmin mín. de primavera (anomalía, °C)",
          decl_ciclon = "Declaratoria por ciclón (año)", decl_ciclon_ant = "Declaratoria por ciclón (año anterior)",
          decl_desastre_ant = "Declaratoria de desastre (año anterior)", roya_2013_2017 = "Años de roya 2013-2017",
          rel_ant = "Rendimiento del año anterior sobre su base (+10 %)", mala_ant = "Mala cosecha el año anterior",
          base_rel = "Base móvil sobre la media del municipio (+10 %)",
          tipologia2 = "Tierra baja tecnificada (vs zona alta)", tipologia3 = "Sierra indígena (vs zona alta)",
          setNames(NOM$nombre, NOM$columna))

# ------------------------------------------------------------------ utilidades
ajusta <- function(y, X, d) glm(as.formula(paste(y, "~", paste(X, collapse = " + "))), data = d, family = binomial)
evalua <- function(y, p) {
  ok <- !is.na(y) & !is.na(p); y <- y[ok]; p <- pmin(pmax(p[ok], 1e-6), 1 - 1e-6)
  roc_ <- roc(y, p, quiet = TRUE, direction = "<")
  ci <- as.numeric(ci.auc(roc_, method = "delong"))
  lp <- qlogis(p)
  cal_int <- coef(glm(y ~ offset(lp), family = binomial))[1]
  cal_pen <- coef(glm(y ~ lp, family = binomial))[2]
  hl <- tryCatch(hoslem.test(y, p, g = 10), error = function(e) NULL)
  list(n = length(y), eventos = sum(y), tasa = mean(y), media_pred = mean(p), auc = ci[2], auc_ic = ci[c(1, 3)],
       brier = mean((p - y)^2), brier_ref = mean((mean(y) - y)^2),
       cal_intercepto = unname(cal_int), cal_pendiente = unname(cal_pen),
       hl_chi2 = if (is.null(hl)) NA else unname(hl$statistic), hl_p = if (is.null(hl)) NA else hl$p.value)
}
fila <- function(modelo, muestra, e) data.frame(modelo = modelo, muestra = muestra, n = e$n, eventos = e$eventos,
  tasa = e$tasa, media_pred = e$media_pred, auc = e$auc, auc_inf = e$auc_ic[1], auc_sup = e$auc_ic[2], brier = e$brier,
  brier_ref = e$brier_ref, cal_intercepto = e$cal_intercepto, cal_pendiente = e$cal_pendiente, hl_chi2 = e$hl_chi2,
  hl_p = e$hl_p)
or_tab <- function(m, modelo) {
  V <- vcovCL(m, cluster = ~cvegeo, type = "HC0")
  ct <- coeftest(m, vcov. = V)
  d <- data.frame(modelo = modelo, variable = rownames(ct), coef = ct[, 1], ee = ct[, 2], p = ct[, 4],
                  or = exp(ct[, 1]), or_inf = exp(ct[, 1] - 1.96 * ct[, 2]), or_sup = exp(ct[, 1] + 1.96 * ct[, 2]),
                  row.names = NULL)
  d$etiqueta <- ifelse(d$variable %in% names(ETIQ), ETIQ[d$variable], d$variable)
  d[d$variable != "(Intercept)", ]
}
vif1 <- function(m) { v <- car::vif(m); if (is.matrix(v)) v[, 1] else v }
umbral_youden <- function(y, p) { r <- roc(y, p, quiet = TRUE, direction = "<")
  as.numeric(coords(r, "best", best.method = "youden", ret = "threshold", transpose = FALSE))[1] }
clasifica <- function(y, p, u) { pr <- as.integer(p >= u); ok <- !is.na(y) & !is.na(p); y <- y[ok]; pr <- pr[ok]
  c(umbral = u, sensibilidad = sum(pr & y) / sum(y), especificidad = sum(!pr & !y) / sum(!y),
    vpp = if (sum(pr)) sum(pr & y) / sum(pr) else NA, alertas = sum(pr)) }

# ------------------------------------------------------------------ modelos con la separación del PRD
D <- P[!is.na(P$mala_15) & P$anio >= 2006, ]
RES <- list(); MET <- list(); OR <- list(); CLS <- list(); PRED <- list(); MOD <- list()
for (mod in list(list("L1 explicativo", X1), list("L2 alerta temprana", X2), list("L3 alerta solo dinámica", X3))) {
  nm <- mod[[1]]; X <- mod[[2]]
  d <- D[complete.cases(D[, c("mala_15", X)]), ]
  tr <- d[d$anio <= FIN_ENTRENA, ]; te <- d[d$anio > FIN_ENTRENA, ]
  m <- ajusta("mala_15", X, tr)
  MOD[[nm]] <- m
  p_tr <- predict(m, tr, type = "response"); p_te <- predict(m, te, type = "response")
  MET[[paste(nm, "e")]] <- fila(nm, "entrenamiento (2006-2018)", evalua(tr$mala_15, p_tr))
  MET[[paste(nm, "p")]] <- fila(nm, "prueba (2019+)", evalua(te$mala_15, p_te))
  OR[[nm]] <- or_tab(m, nm)
  u <- umbral_youden(tr$mala_15, p_tr)
  CLS[[nm]] <- rbind(data.frame(modelo = nm, muestra = "entrenamiento", t(clasifica(tr$mala_15, p_tr, u))),
                     data.frame(modelo = nm, muestra = "prueba", t(clasifica(te$mala_15, p_te, u))))
  PRED[[nm]] <- data.frame(modelo = nm, cvegeo = c(tr$cvegeo, te$cvegeo), anio = c(tr$anio, te$anio),
                           mala_15 = c(tr$mala_15, te$mala_15), prob = c(p_tr, p_te),
                           muestra = rep(c("entrenamiento", "prueba"), c(nrow(tr), nrow(te))))
  RES[[nm]] <- list(n_entrena = nrow(tr), n_prueba = nrow(te), anios_prueba = range(te$anio),
                    vif_max = r3(max(vif1(lm(as.formula(paste("mala_15 ~", paste(X, collapse = " + "))), data = tr)))))
}
# referencias en la prueba: tasa histórica del municipio y persistencia
te2 <- D[D$anio > FIN_ENTRENA, ]
tasa_hist <- tapply(D$mala_15[D$anio <= FIN_ENTRENA], D$cvegeo[D$anio <= FIN_ENTRENA], mean)
MET$ref1 <- fila("referencia: tasa histórica del municipio", "prueba (2019+)", evalua(te2$mala_15, tasa_hist[te2$cvegeo]))
MET$ref2 <- fila("referencia: persistencia (mala el año anterior)", "prueba (2019+)",
                 evalua(te2$mala_15, ifelse(is.na(te2$mala_ant), NA, 0.05 + 0.9 * te2$mala_ant)))

# ------------------------------------------------------------------ ventana creciente (L2 y L3)
ventana <- function(X, nm) {
  d2 <- D[complete.cases(D[, c("mala_15", X)]), ]
  do.call(rbind, lapply(INICIO_VENTANA:max(d2$anio), function(a) {
    tr <- d2[d2$anio < a, ]; te <- d2[d2$anio == a, ]
    if (!nrow(te)) return(NULL)
    data.frame(modelo = nm, anio = a, cvegeo = te$cvegeo, mala_15 = te$mala_15,
               prob = predict(ajusta("mala_15", X, tr), te, type = "response"))
  }))
}
VC <- list(L2 = ventana(X2, "L2 ventana creciente"), L3 = ventana(X3, "L3 ventana creciente"))
for (k in names(VC)) MET[[paste0("vc", k)]] <- fila(VC[[k]]$modelo[1], sprintf("%d-%d, un año a la vez", INICIO_VENTANA,
                                                    max(VC[[k]]$anio)), evalua(VC[[k]]$mala_15, VC[[k]]$prob))
vc <- VC$L3
vc_anio <- do.call(rbind, lapply(VC, function(v) do.call(rbind, lapply(split(v, v$anio), function(d) data.frame(
  modelo = d$modelo[1], anio = d$anio[1], n = nrow(d), tasa = mean(d$mala_15), media_pred = mean(d$prob),
  auc = if (length(unique(d$mala_15)) == 2) as.numeric(auc(roc(d$mala_15, d$prob, quiet = TRUE, direction = "<"))) else NA)))))

# ------------------------------------------------------------------ sensibilidad de la respuesta (L2)
for (y in c("mala_10", "mala_20", "mala_15_fija")) {
  d <- P[!is.na(P[[y]]) & P$anio >= 2006 & complete.cases(P[, X2]), ]
  tr <- d[d$anio <= FIN_ENTRENA, ]; te <- d[d$anio > FIN_ENTRENA, ]
  m <- ajusta(y, X2, tr)
  MET[[y]] <- fila(paste("L2 con", y), "prueba (2019+)", evalua(te[[y]], predict(m, te, type = "response")))
  OR[[y]] <- or_tab(m, paste("L2 con", y))
}

# ------------------------------------------------------------------ comparación L2 contra L3 (decisión de Arturo:
# se reportan los dos sistemas de alerta). DeLong pareado sobre los mismos municipio-año y coincidencia de los
# TOP_K municipios con más riesgo de cada año (lo que recibiría la alerta).
TOP_K <- 10
compara <- function(a, b, etiqueta) {
  m <- merge(a[, c("cvegeo", "anio", "mala_15", "prob")], b[, c("cvegeo", "anio", "prob")], by = c("cvegeo", "anio"),
             suffixes = c("_L2", "_L3"))
  r2 <- roc(m$mala_15, m$prob_L2, quiet = TRUE, direction = "<"); r3_ <- roc(m$mala_15, m$prob_L3, quiet = TRUE, direction = "<")
  dl <- roc.test(r2, r3_, paired = TRUE, method = "delong")
  top <- do.call(rbind, lapply(split(m, m$anio), function(d) {
    t2 <- d$cvegeo[order(-d$prob_L2)][1:min(TOP_K, nrow(d))]; t3 <- d$cvegeo[order(-d$prob_L3)][1:min(TOP_K, nrow(d))]
    data.frame(muestra = etiqueta, anio = d$anio[1], eventos = sum(d$mala_15), comunes_top = length(intersect(t2, t3)),
               aciertos_L2 = sum(d$mala_15[d$cvegeo %in% t2]), aciertos_L3 = sum(d$mala_15[d$cvegeo %in% t3]),
               spearman = cor(d$prob_L2, d$prob_L3, method = "spearman"))
  }))
  list(top = top, resumen = list(muestra = etiqueta, n = nrow(m), eventos = sum(m$mala_15),
       auc_L2 = r3(as.numeric(auc(r2))), auc_L3 = r3(as.numeric(auc(r3_))), delong_z = r3(unname(dl$statistic)),
       delong_p = signif(dl$p.value, 3), spearman_global = r3(cor(m$prob_L2, m$prob_L3, method = "spearman")),
       comunes_top_media = r3(mean(top$comunes_top)), aciertos_top_L2 = sum(top$aciertos_L2),
       aciertos_top_L3 = sum(top$aciertos_L3), eventos_en_anios = sum(top$eventos)))
}
CMP <- list(compara(PRED[["L2 alerta temprana"]][PRED[["L2 alerta temprana"]]$muestra == "prueba", ],
                    PRED[["L3 alerta solo dinámica"]][PRED[["L3 alerta solo dinámica"]]$muestra == "prueba", ], "prueba 2019+"),
            compara(VC$L2, VC$L3, sprintf("ventana creciente %d+", INICIO_VENTANA)))
RES$comparacion_L2_L3 <- lapply(CMP, `[[`, "resumen")
write.csv(do.call(rbind, lapply(CMP, `[[`, "top")), file.path(out, "logistica_comparacion_L2_L3.csv"), row.names = FALSE,
          fileEncoding = "UTF-8")

METT <- do.call(rbind, MET); ORT <- do.call(rbind, OR); CLST <- do.call(rbind, CLS); PREDT <- do.call(rbind, PRED)
wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(METT, "logistica_metricas.csv")
wcsv(ORT, "logistica_razones_momios.csv")
wcsv(CLST, "logistica_clasificacion.csv")
wcsv(vc_anio, "logistica_ventana_creciente_por_anio.csv")
# coeficientes y covarianza de L2 (único modelo de alerta con clima), para los escenarios (etapa 6)
m2 <- MOD[["L2 alerta temprana"]]
wcsv(data.frame(variable = names(coef(m2)), coef = coef(m2), vcov(m2), check.names = FALSE), "logistica_L2_coef_vcov.csv")
wcsv(rbind(PREDT, do.call(rbind, lapply(VC, function(v) data.frame(v[, c("modelo", "cvegeo", "anio", "mala_15", "prob")],
                                                                    muestra = "ventana creciente")))), "logistica_predicciones.csv")

RES$metricas <- lapply(split(METT, seq_len(nrow(METT))), function(r) list(
  modelo = r$modelo, muestra = r$muestra, n = r$n, eventos = r$eventos, tasa = r3(r$tasa), media_pred = r3(r$media_pred),
  auc = r3(r$auc), auc_ic = r3(c(r$auc_inf, r$auc_sup)), brier = r3(r$brier), brier_ref = r3(r$brier_ref),
  cal = r3(c(intercepto = r$cal_intercepto, pendiente = r$cal_pendiente)), hl_p = signif(r$hl_p, 3)))
names(RES$metricas) <- NULL
RES$razones_momios_significativas <- lapply(split(ORT[ORT$p < 0.05, ], ORT$modelo[ORT$p < 0.05]), function(d)
  setNames(lapply(seq_len(nrow(d)), function(i) list(or = r3(d$or[i]), ic = r3(c(d$or_inf[i], d$or_sup[i])), p = signif(d$p[i], 3))),
           d$variable))
RES$clasificacion <- CLST
RES$ventana_por_anio <- vc_anio
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null", dataframe = "rows"),
           file.path(out, "logistica_resumen.json"), useBytes = TRUE)

# ------------------------------------------------------------------ figuras
COL <- c("#1f4e79", "#c0504d", "#2e7d32", "#b8860b")
png(file.path(out, "figuras", "fig_09_logistica_roc.png"), width = 2400, height = 1100, res = 200)
par(mfrow = c(1, 2), mar = c(4.2, 4.2, 3, 1))
for (mu in c("entrenamiento", "prueba")) {
  plot(NA, xlim = c(0, 1), ylim = c(0, 1), xlab = "1 - especificidad", ylab = "Sensibilidad",
       main = if (mu == "prueba") "Prueba 2019+" else "Entrenamiento 2006-2018"); abline(0, 1, lty = 3, col = "grey50")
  lg <- character(0)
  for (i in seq_along(PRED)) {
    d <- PRED[[i]][PRED[[i]]$muestra == mu, ]; r <- roc(d$mala_15, d$prob, quiet = TRUE, direction = "<")
    lines(1 - r$specificities, r$sensitivities, col = COL[i], lwd = 2)
    lg <- c(lg, sprintf("%s (AUC %.2f)", names(PRED)[i], as.numeric(auc(r))))
  }
  if (mu == "prueba") { r <- roc(te2$mala_15, tasa_hist[te2$cvegeo], quiet = TRUE, direction = "<")
    lines(1 - r$specificities, r$sensitivities, col = "grey40", lwd = 1.5, lty = 2)
    lg <- c(lg, sprintf("tasa histórica del municipio (AUC %.2f)", as.numeric(auc(r))))
    r <- roc(vc$mala_15, vc$prob, quiet = TRUE, direction = "<")
    lines(1 - r$specificities, r$sensitivities, col = COL[4], lwd = 1.5, lty = 4)
    lg <- c(lg, sprintf("L3 ventana creciente 2010+ (AUC %.2f)", as.numeric(auc(r)))) }
  legend("bottomright", bty = "n", cex = 0.7, legend = lg, col = c(COL[seq_along(PRED)], if (mu == "prueba") c("grey40", COL[4])),
         lwd = 2, lty = c(rep(1, length(PRED)), if (mu == "prueba") c(2, 4)))
}
invisible(dev.off())

cal_plot <- function(y, p, ...) {
  g <- cut(p, unique(quantile(p, seq(0, 1, 0.1))), include.lowest = TRUE)
  points(tapply(p, g, mean), tapply(y, g, mean), ...)
}
png(file.path(out, "figuras", "fig_10_logistica_calibracion.png"), width = 2400, height = 1100, res = 200)
par(mfrow = c(1, 2), mar = c(4.2, 4.2, 3, 1))
plot(NA, xlim = c(0, 1), ylim = c(0, 1), xlab = "Probabilidad predicha (media del decil)", ylab = "Frecuencia observada",
     main = "Calibración en la prueba 2019+"); abline(0, 1, lty = 3, col = "grey50")
for (i in seq_along(PRED)) { d <- PRED[[i]][PRED[[i]]$muestra == "prueba", ]; cal_plot(d$mala_15, d$prob, pch = 19, col = COL[i], type = "b") }
legend("topleft", bty = "n", cex = 0.75, legend = names(PRED), col = COL[seq_along(PRED)], pch = 19)
va2 <- vc_anio[vc_anio$modelo == "L2 ventana creciente", ]; va3 <- vc_anio[vc_anio$modelo == "L3 ventana creciente", ]
plot(va3$anio, va3$tasa, type = "b", pch = 19, col = "grey30", ylim = c(0, 1), xlab = "Año",
     ylab = "Proporción de municipios", main = "Ventana creciente: observado y predicho")
lines(va2$anio, va2$media_pred, type = "b", pch = 1, col = COL[2], lwd = 2)
lines(va3$anio, va3$media_pred, type = "b", pch = 2, col = COL[3], lwd = 2)
abline(v = FIN_ENTRENA + 0.5, lty = 3, col = "grey50")
legend("topright", bty = "n", cex = 0.75, legend = c("tasa observada de mala cosecha", "predicha L2", "predicha L3"),
       col = c("grey30", COL[2], COL[3]), pch = c(19, 1, 2), lty = 1)
invisible(dev.off())

png(file.path(out, "figuras", "fig_11_logistica_razones_momios.png"), width = 2400, height = 1300, res = 200)
par(mfrow = c(1, 2), mar = c(4.2, 17, 3, 1))
for (nm in names(PRED)[1:2]) {
  d <- OR[[nm]]; d <- d[order(d$or), ]; y <- seq_len(nrow(d))
  plot(d$or, y, log = "x", xlim = range(d$or_inf, d$or_sup), pch = 19, col = ifelse(d$p < 0.05, "#1f4e79", "grey60"),
       yaxt = "n", ylab = "", xlab = "Razón de momios (escala log)", main = nm)
  segments(d$or_inf, y, d$or_sup, y, col = ifelse(d$p < 0.05, "#1f4e79", "grey60"), lwd = 2)
  axis(2, at = y, labels = d$etiqueta, las = 1, cex.axis = 0.6); abline(v = 1, lty = 3)
}
invisible(dev.off())
cat("listo\n")
