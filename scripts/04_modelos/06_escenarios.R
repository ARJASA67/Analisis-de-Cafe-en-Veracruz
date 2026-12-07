# Escenarios climáticos y techo de inversión (Fase 4, etapa 6 del PRD)
#
# Aplica los coeficientes de las etapas 4 (regresión) y 5 (logística) a escenarios simples:
# +1 °C, +2 °C, -10 % de lluvia y su combinación. No se proyecta clima propio (sección de alcance del PRD).
#
# Rendimiento: rango entre dos modelos (decisión de Arturo, sesión 6).
#   A  modelo final (M1, efectos de municipio y año): solo se calientan los extremos de primavera
#      (tmax_max_prim, tmin_min_prim). Las medias anuales varían ~0.1 °C dentro del municipio una vez quitados
#      los efectos de año, así que moverlas 1 °C sería extrapolar ~10 desviaciones (daba +33 %).
#   B  M6 (efectos de municipio, sin efectos de año, con roya, precio real y tendencia): se calientan las cuatro
#      temperaturas; aquí sí entra el calentamiento común a todos los municipios.
#   La lluvia baja 10 % sobre la normal 2003-2025 de cada municipio (anual y de primavera) en los dos modelos.
#   Cambio en ln(rend) del municipio i: e_i = d_i' b; cambio en % = 100 (exp(e_i) - 1).
#   IC 95 %: método delta con la covarianza Driscoll-Kraay. En el municipio, en la escala log; en los
#   agregados (tipología y estado), sobre el nivel: g = sum_i W_i exp(e_i) d_i, ee = sqrt(g' V g).
#
# Pérdida (PRD): t = cambio de rendimiento x superficie cosechada = cambio en % x producción base, con la
#   superficie fija; pesos = t x precio medio rural real (pesos de 2025). Base: promedio 2019-2025 (siete años
#   completos en los 99 municipios, después de la roya). Producción en café cereza (SIAP).
# Techo de inversión: valor presente de la pérdida anual a 5 y 10 años con la tasa social de descuento de 10 %
#   real (SHCP). Es lo máximo que vale la pena gastar si una medida evitara toda la pérdida; para una medida
#   que cuesta C por hectárea y evita una fracción f, beneficio/costo = f x techo por hectárea / C.
# Riesgo de mala cosecha: L2 (único modelo de alerta con clima) sobre las predicciones de entrenamiento
#   2007-2018, desplazando las anomalías de primavera. El clima de L2 no se sostiene fuera de muestra
#   (AUC 0.35 en la prueba), así que el cambio por escenario se da como rango entre L3 (sin clima: no cambia)
#   y L2 (decisión de Arturo, G7).
#
# Dos líneas de presupuesto separadas (decisión de Arturo, G12; no se suman porque se traslapan: el cambio
# del rendimiento medio de la línea 1 ya incluye parte de los años malos):
#   Línea 1, pérdida crónica: el cambio del rendimiento medio de arriba. Justifica medidas de adaptación
#     (renovación, sombra, asistencia técnica).
#   Línea 2, pérdida esperada por mala cosecha: P_i x severidad_i x valor base_i, con P_i la frecuencia de
#     mala_15 en 2006-2025 y la severidad la caída media bajo la base móvil en esos años (si el municipio no
#     tuvo eventos, la de su tipología). Con el clima actual es el techo de la alerta temprana y el seguro; en
#     cada escenario P_i se mueve con los momios de L2: P'_i = logit^-1(logit P_i + b' d_i). Sensibilidad de
#     P_i: 2006-2018 (años de roya) y 2019-2025 (después de la roya).
#
# Lee outputs/fase4/regresion_final_coef_vcov.csv, regresion_m6_coef_vcov.csv, logistica_L2_coef_vcov.csv,
#   logistica_predicciones.csv, data/processed/panel_modelado_municipio_anio.csv y tipologias_municipio.csv.
# Salidas: outputs/fase4/escenarios_*.csv, escenarios_resumen.json, figuras fig_12 y fig_13.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/06_escenarios.R (después de 04 y 05).

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages(library(jsonlite))
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
dir.create(file.path(out, "figuras"), showWarnings = FALSE, recursive = TRUE)
r3 <- function(x) round(x, 3)
Z <- qnorm(0.975)

BASE <- 2019:2025
TASA <- 0.10
HORIZONTES <- c(5, 10)
ESC <- data.frame(escenario = c("+1 °C", "+2 °C", "-10 % de lluvia", "+1 °C y -10 % de lluvia", "+2 °C y -10 % de lluvia"),
                  dT = c(1, 2, 0, 1, 2), dLluvia = c(0, 0, -0.1, -0.1, -0.1))
VAR <- list(
  A = list(nombre = "A: modelo final, extremos de primavera", archivo = "regresion_final_coef_vcov.csv",
           temp = c("tmax_max_prim", "tmin_min_prim")),
  B = list(nombre = "B: M6 sin efectos de año, todas las temperaturas", archivo = "regresion_m6_coef_vcov.csv",
           temp = c("tmax_media_anual", "tmin_media_anual", "tmax_max_prim", "tmin_min_prim")))
LLUVIA <- c("ppt_anual", "ppt_prim")

lee_cv <- function(f) {
  x <- read.csv(file.path(out, f), check.names = FALSE, encoding = "UTF-8")
  list(b = setNames(x$coef, x$variable), V = as.matrix(x[, x$variable]) |> `rownames<-`(x$variable))
}
P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
T <- read.csv(file.path(raiz, "data/processed/tipologias_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
NOM_T <- tapply(T$nombre_tipologia, T$tipologia, `[`, 1)

# ------------------------------------------------------------------ base por municipio
B <- P[P$anio %in% BASE, ]
base <- data.frame(cvegeo = sort(unique(P$cvegeo)))
base$municipio <- tapply(P$municipio, P$cvegeo, `[`, 1)[base$cvegeo]
base$prod_t <- tapply(B$produccion_mod_t, B$cvegeo, mean, na.rm = TRUE)[base$cvegeo]
base$cosechada_ha <- tapply(B$cosechada_mod_ha, B$cvegeo, mean, na.rm = TRUE)[base$cvegeo]
base$valor_mxn <- tapply(B$valor_real_2025, B$cvegeo, mean, na.rm = TRUE)[base$cvegeo]
base$precio_t <- base$valor_mxn / base$prod_t                     # precio medio ponderado por la producción
base$rend_t_ha <- base$prod_t / base$cosechada_ha
base$ppt_anual_normal <- tapply(P$ppt_anual, P$cvegeo, mean, na.rm = TRUE)[base$cvegeo]
base$ppt_prim_normal <- tapply(P$ppt_prim, P$cvegeo, mean, na.rm = TRUE)[base$cvegeo]
base <- merge(base, T[, c("cvegeo", "tipologia", "nombre_tipologia")], by = "cvegeo")
for (v in names(base)) if (is.array(base[[v]])) base[[v]] <- as.vector(base[[v]])   # tapply deja arreglos 1-D
stopifnot(nrow(base) == 99, !anyNA(base[, c("prod_t", "valor_mxn", "cosechada_ha")]))

# ------------------------------------------------------------------ rendimiento, t y pesos
# matriz de desplazamientos d_i (municipio x coeficiente) para un escenario y una variante
desplaza <- function(esc, v) {
  vars <- c(v$temp, LLUVIA)
  D <- matrix(0, nrow(base), length(vars), dimnames = list(base$cvegeo, vars))
  D[, v$temp] <- esc$dT
  D[, "ppt_anual"] <- esc$dLluvia * base$ppt_anual_normal
  D[, "ppt_prim"] <- esc$dLluvia * base$ppt_prim_normal
  D
}
agrega <- function(D, b, V, e, W) {                                 # cambio en el nivel sum W_i (exp(e_i) - 1)
  pto <- sum(W * (exp(e) - 1)); g <- colSums(W * exp(e) * D); s <- sqrt(as.numeric(t(g) %*% V %*% g))
  c(pto = pto, inf = pto - Z * s, sup = pto + Z * s)
}
MUN <- list(); AGR <- list()
for (k in names(VAR)) {
  v <- VAR[[k]]; cv <- lee_cv(v$archivo)
  for (j in seq_len(nrow(ESC))) {
    esc <- ESC[j, ]; D <- desplaza(esc, v)
    b <- cv$b[colnames(D)]; V <- cv$V[colnames(D), colnames(D)]
    e <- as.numeric(D %*% b); s <- sqrt(rowSums((D %*% V) * D))
    pct <- 100 * (exp(cbind(e, e - Z * s, e + Z * s)) - 1)
    MUN[[paste(k, j)]] <- data.frame(variante = k, escenario = esc$escenario, cvegeo = base$cvegeo,
      municipio = base$municipio, tipologia = base$tipologia, cambio_pct = pct[, 1], pct_inf = pct[, 2], pct_sup = pct[, 3],
      cambio_t = base$prod_t * pct[, 1] / 100, t_inf = base$prod_t * pct[, 2] / 100, t_sup = base$prod_t * pct[, 3] / 100,
      cambio_mxn = base$valor_mxn * pct[, 1] / 100, mxn_inf = base$valor_mxn * pct[, 2] / 100,
      mxn_sup = base$valor_mxn * pct[, 3] / 100)
    grupos <- c(list(Veracruz = rep(TRUE, nrow(base))), lapply(split(seq_len(nrow(base)), base$tipologia),
                                                               function(i) seq_len(nrow(base)) %in% i))
    names(grupos)[-1] <- paste0("tipologia_", names(grupos)[-1])
    for (gn in names(grupos)) {
      i <- grupos[[gn]]
      t_ <- agrega(D[i, , drop = FALSE], b, V, e[i], base$prod_t[i])
      m_ <- agrega(D[i, , drop = FALSE], b, V, e[i], base$valor_mxn[i])
      AGR[[paste(k, j, gn)]] <- data.frame(variante = k, escenario = esc$escenario, unidad = gn,
        municipios = sum(i), prod_base_t = sum(base$prod_t[i]), cosechada_ha = sum(base$cosechada_ha[i]),
        valor_base_mxn = sum(base$valor_mxn[i]),
        cambio_pct = 100 * t_[["pto"]] / sum(base$prod_t[i]), pct_inf = 100 * t_[["inf"]] / sum(base$prod_t[i]),
        pct_sup = 100 * t_[["sup"]] / sum(base$prod_t[i]),
        cambio_t = t_[["pto"]], t_inf = t_[["inf"]], t_sup = t_[["sup"]],
        cambio_mxn = m_[["pto"]], mxn_inf = m_[["inf"]], mxn_sup = m_[["sup"]])
    }
  }
}
MUN <- do.call(rbind, MUN); AGR <- do.call(rbind, AGR); rownames(MUN) <- rownames(AGR) <- NULL
AGR$nombre <- ifelse(AGR$unidad == "Veracruz", "Veracruz (99 municipios)",
                     NOM_T[sub("tipologia_", "", AGR$unidad)])

# ------------------------------------------------------------------ rango entre A y B y techo de inversión
anualidad <- function(h) sum((1 + TASA)^-(seq_len(h)))
FA <- setNames(sapply(HORIZONTES, anualidad), paste0(HORIZONTES, "_anios"))
RANGO <- do.call(rbind, lapply(split(AGR, list(AGR$escenario, AGR$unidad), drop = TRUE), function(d) {
  a <- d[d$variante == "A", ]; b <- d[d$variante == "B", ]
  perdida <- -c(a$cambio_mxn, b$cambio_mxn)                         # pérdida anual en pesos (positiva = pierde)
  techo_hi <- max(0, perdida); techo_lo <- max(0, min(perdida))
  data.frame(escenario = a$escenario, unidad = a$unidad, nombre = a$nombre, municipios = a$municipios,
    prod_base_t = a$prod_base_t, cosechada_ha = a$cosechada_ha, valor_base_mxn = a$valor_base_mxn,
    pct_A = a$cambio_pct, pct_A_inf = a$pct_inf, pct_A_sup = a$pct_sup,
    pct_B = b$cambio_pct, pct_B_inf = b$pct_inf, pct_B_sup = b$pct_sup,
    t_A = a$cambio_t, t_B = b$cambio_t, mxn_A = a$cambio_mxn, mxn_B = b$cambio_mxn,
    perdida_anual_mxn_min = techo_lo, perdida_anual_mxn_max = techo_hi,
    techo_5_min = techo_lo * FA[["5_anios"]], techo_5_max = techo_hi * FA[["5_anios"]],
    techo_10_min = techo_lo * FA[["10_anios"]], techo_10_max = techo_hi * FA[["10_anios"]],
    techo_10_ha_min = techo_lo * FA[["10_anios"]] / a$cosechada_ha,
    techo_10_ha_max = techo_hi * FA[["10_anios"]] / a$cosechada_ha,
    ic_envolvente_pct_inf = min(a$pct_inf, b$pct_inf), ic_envolvente_pct_sup = max(a$pct_sup, b$pct_sup))
}))
RANGO <- RANGO[order(match(RANGO$unidad, c("Veracruz", paste0("tipologia_", 1:3))), match(RANGO$escenario, ESC$escenario)), ]
rownames(RANGO) <- NULL

# ------------------------------------------------------------------ riesgo de mala cosecha con L2
L2 <- lee_cv("logistica_L2_coef_vcov.csv")
PR <- read.csv(file.path(out, "logistica_predicciones.csv"), colClasses = c(cvegeo = "character"), encoding = "UTF-8")
PR <- PR[PR$modelo == "L2 alerta temprana" & PR$muestra == "entrenamiento", ]
PR <- merge(PR, T[, c("cvegeo", "tipologia")], by = "cvegeo")
ppt_prim_ref <- tapply(P$ppt_prim[P$anio <= 2018], P$cvegeo[P$anio <= 2018], mean)  # misma referencia que 05
AN <- c("an_ppt_prim", "an_tmax_max_prim", "an_tmin_min_prim")
RIESGO <- list()
for (j in seq_len(nrow(ESC))) {
  esc <- ESC[j, ]
  D <- cbind(an_ppt_prim = esc$dLluvia * ppt_prim_ref[PR$cvegeo] / 100, an_tmax_max_prim = esc$dT, an_tmin_min_prim = esc$dT)
  b <- L2$b[AN]; V <- L2$V[AN, AN]
  eta <- qlogis(PR$prob); p1 <- plogis(eta + as.numeric(D %*% b))
  for (gn in c("Veracruz", 1:3)) {
    i <- if (gn == "Veracruz") rep(TRUE, nrow(PR)) else PR$tipologia == gn
    dp <- mean(p1[i] - PR$prob[i]); g <- colMeans(p1[i] * (1 - p1[i]) * D[i, , drop = FALSE])
    s <- sqrt(as.numeric(t(g) %*% V %*% g))
    RIESGO[[paste(j, gn)]] <- data.frame(escenario = esc$escenario,
      unidad = if (gn == "Veracruz") "Veracruz" else paste0("tipologia_", gn),
      n = sum(i), prob_base = mean(PR$prob[i]), prob_escenario = mean(p1[i]),
      cambio_pp = 100 * dp, pp_inf = 100 * (dp - Z * s), pp_sup = 100 * (dp + Z * s))
  }
}
RIESGO <- do.call(rbind, RIESGO); rownames(RIESGO) <- NULL

# ------------------------------------------------------------------ línea 2: pérdida esperada por mala cosecha
H <- P[P$anio >= 2006 & !is.na(P$mala_15) & !is.na(P$rendimiento_t_ha), ]
H$caida <- pmax(0, 1 - H$rendimiento_t_ha / H$base_movil5)
H <- merge(H, T[, c("cvegeo", "tipologia")], by = "cvegeo")
PERIODOS <- list("2006-2025 (principal)" = 2006:2025, "2006-2018 (años de roya)" = 2006:2018,
                 "2019-2025 (después de la roya)" = 2019:2025)
sev_tip <- tapply(H$caida[H$mala_15 == 1], H$tipologia[H$mala_15 == 1], mean)
LINEA2 <- list(); LINEA2_MUN <- NULL
for (pn in names(PERIODOS)) {
  h <- H[H$anio %in% PERIODOS[[pn]], ]
  pr <- as.numeric(tapply(h$mala_15, h$cvegeo, mean)[base$cvegeo]); pr[is.na(pr)] <- 0
  sv <- as.numeric(tapply(h$caida[h$mala_15 == 1], h$cvegeo[h$mala_15 == 1], mean)[base$cvegeo])
  sv[is.na(sv)] <- sev_tip[as.character(base$tipologia[is.na(sv)])]
  for (j in seq_len(nrow(ESC))) {
    esc <- ESC[j, ]
    D <- cbind(an_ppt_prim = esc$dLluvia * as.numeric(ppt_prim_ref[base$cvegeo]) / 100, an_tmax_max_prim = esc$dT,
               an_tmin_min_prim = esc$dT)
    b <- L2$b[AN]; V <- L2$V[AN, AN]
    p1 <- plogis(qlogis(pr) + as.numeric(D %*% b))
    W <- sv * base$valor_mxn
    if (pn == names(PERIODOS)[1]) LINEA2_MUN <- rbind(LINEA2_MUN, data.frame(escenario = esc$escenario,
      cvegeo = base$cvegeo, municipio = base$municipio, tipologia = base$tipologia, prob_actual = pr, severidad = sv,
      perdida_actual_mxn = pr * W, perdida_L2_mxn = p1 * W, row.names = NULL))
    for (gn in c("Veracruz", 1:3)) {
      i <- if (gn == "Veracruz") rep(TRUE, nrow(base)) else base$tipologia == gn
      act <- sum(pr[i] * W[i]); l2 <- sum(p1[i] * W[i])
      g <- colSums(W[i] * p1[i] * (1 - p1[i]) * D[i, , drop = FALSE]); s <- sqrt(as.numeric(t(g) %*% V %*% g))
      LINEA2[[paste(pn, j, gn)]] <- data.frame(periodo_prob = pn, escenario = esc$escenario,
        unidad = if (gn == "Veracruz") "Veracruz" else paste0("tipologia_", gn),
        prob_media = weighted.mean(pr[i], base$valor_mxn[i]), severidad_media = weighted.mean(sv[i], base$valor_mxn[i]),
        perdida_actual_mxn = act, perdida_escenario_L3_mxn = act, perdida_escenario_L2_mxn = l2,
        L2_inf = l2 - Z * s, L2_sup = l2 + Z * s,
        techo_5_actual = act * FA[["5_anios"]], techo_10_actual = act * FA[["10_anios"]],
        techo_10_escenario_max = max(act, l2) * FA[["10_anios"]],
        techo_10_ha_actual = act * FA[["10_anios"]] / sum(base$cosechada_ha[i]))
    }
  }
}
LINEA2 <- do.call(rbind, LINEA2); rownames(LINEA2) <- NULL

# ------------------------------------------------------------------ salidas
wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(MUN, "escenarios_municipio.csv")
wcsv(AGR, "escenarios_agregados.csv")
wcsv(RANGO, "escenarios_rango_techo.csv")
wcsv(RIESGO, "escenarios_riesgo_L2.csv")
wcsv(LINEA2, "escenarios_linea2_mala_cosecha.csv")
wcsv(LINEA2_MUN, "escenarios_linea2_municipio.csv")
wcsv(base, "escenarios_base_municipio.csv")

mill <- function(x) r3(x / 1e6)
RES <- list(
  parametros = list(periodo_base = range(BASE), tasa_descuento = TASA, factor_anualidad = r3(FA),
                    escenarios = ESC, variantes = lapply(VAR, function(v) list(nombre = v$nombre, temperaturas = v$temp)),
                    lluvia = "-10 % sobre la normal 2003-2025 de cada municipio, anual y de primavera"),
  base_estado = list(municipios = nrow(base), produccion_t = round(sum(base$prod_t)),
                     cosechada_ha = round(sum(base$cosechada_ha)), valor_mill_mxn_2025 = mill(sum(base$valor_mxn)),
                     precio_medio_mxn_t = round(sum(base$valor_mxn) / sum(base$prod_t))),
  estado = lapply(split(RANGO[RANGO$unidad == "Veracruz", ], RANGO$escenario[RANGO$unidad == "Veracruz"]), function(d) list(
    pct_A = r3(c(d$pct_A, d$pct_A_inf, d$pct_A_sup)), pct_B = r3(c(d$pct_B, d$pct_B_inf, d$pct_B_sup)),
    t_A = round(d$t_A), t_B = round(d$t_B), mill_mxn_A = mill(d$mxn_A), mill_mxn_B = mill(d$mxn_B),
    techo_10_mill_mxn = mill(c(d$techo_10_min, d$techo_10_max)), techo_10_mxn_ha = round(c(d$techo_10_ha_min, d$techo_10_ha_max)))),
  tipologias = lapply(split(RANGO[RANGO$unidad != "Veracruz", ], RANGO$unidad[RANGO$unidad != "Veracruz"]), function(dd) list(
    nombre = dd$nombre[1], municipios = dd$municipios[1], produccion_t = round(dd$prod_base_t[1]),
    escenarios = lapply(split(dd, dd$escenario), function(d) list(pct_A = r3(d$pct_A), pct_B = r3(d$pct_B),
      mill_mxn_A = mill(d$mxn_A), mill_mxn_B = mill(d$mxn_B),
      techo_10_mxn_ha = round(c(d$techo_10_ha_min, d$techo_10_ha_max)))))),
  riesgo_L2 = lapply(split(RIESGO[RIESGO$unidad == "Veracruz", ], RIESGO$escenario[RIESGO$unidad == "Veracruz"]), function(d)
    list(prob_base = r3(d$prob_base), prob_escenario = r3(d$prob_escenario), cambio_pp = r3(c(d$cambio_pp, d$pp_inf, d$pp_sup)))),
  linea2_mala_cosecha = lapply(split(LINEA2[LINEA2$unidad == "Veracruz", ], LINEA2$periodo_prob[LINEA2$unidad == "Veracruz"]),
    function(dd) list(prob_media = r3(dd$prob_media[1]), severidad_media = r3(dd$severidad_media[1]),
      perdida_actual_mill_mxn = mill(dd$perdida_actual_mxn[1]), techo_10_actual_mill_mxn = mill(dd$techo_10_actual[1]),
      techo_10_ha_actual = round(dd$techo_10_ha_actual[1]),
      escenarios_mill_mxn = lapply(split(dd, dd$escenario), function(d) mill(c(L3 = d$perdida_escenario_L3_mxn,
        L2 = d$perdida_escenario_L2_mxn, L2_inf = d$L2_inf, L2_sup = d$L2_sup))))),
  notas = c("Línea 1 (pérdida crónica) y línea 2 (mala cosecha) no se suman: se traslapan.","A no mueve las medias anuales: con efectos de año no están identificadas para +1 °C.",
            "Con la lluvia los coeficientes son negativos (menos lluvia, más rendimiento) y no significativos.",
            "El techo usa la pérdida anual del escenario completo desde el año 1: es una cota superior.",
            "El riesgo con L2 es ilustrativo: el clima de primavera no predice fuera de muestra (AUC 0.35)."))
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "escenarios_resumen.json"), useBytes = TRUE)

# ------------------------------------------------------------------ figuras
COLV <- c(A = "#1f4e79", B = "#c0504d")
forest <- function(d, col_p, col_i, col_s, xlab, main) {
  y <- rev(seq_len(nrow(ESC))); off <- c(A = 0.15, B = -0.15)
  rng <- range(0, d[[col_i]], d[[col_s]])
  plot(NA, xlim = rng, ylim = c(0.5, nrow(ESC) + 0.5), yaxt = "n", ylab = "", xlab = xlab, main = main, cex.main = 0.95)
  axis(2, at = y, labels = ESC$escenario, las = 1, cex.axis = 0.8)
  abline(v = 0, lty = 3, col = "grey40")
  for (k in names(VAR)) {
    dk <- d[d$variante == k, ]; yy <- y[match(dk$escenario, ESC$escenario)] + off[[k]]
    segments(dk[[col_i]], yy, dk[[col_s]], yy, col = COLV[[k]], lwd = 2); points(dk[[col_p]], yy, pch = 19, col = COLV[[k]])
  }
}
png(file.path(out, "figuras", "fig_12_escenarios_estado.png"), width = 2400, height = 1100, res = 200)
par(mfrow = c(1, 2), mar = c(4.5, 11, 3, 1), oma = c(2.5, 0, 0, 0))
dv <- AGR[AGR$unidad == "Veracruz", ]
forest(dv, "cambio_pct", "pct_inf", "pct_sup", "% de cambio en la producción", "Veracruz: cambio en la producción")
dv[, c("m", "mi", "ms")] <- dv[, c("cambio_mxn", "mxn_inf", "mxn_sup")] / 1e6
forest(dv, "m", "mi", "ms", "millones de pesos de 2025 por año", "Veracruz: cambio en el valor")
par(fig = c(0, 1, 0, 1), oma = c(0, 0, 0, 0), mar = c(0, 0, 0, 0), new = TRUE)
plot(0, 0, type = "n", bty = "n", xaxt = "n", yaxt = "n", xlab = "", ylab = "")
legend("bottom", horiz = TRUE, bty = "n", cex = 0.8, col = COLV, pch = 19, lwd = 2,
       legend = sapply(VAR, `[[`, "nombre"))
invisible(dev.off())

png(file.path(out, "figuras", "fig_13_escenarios_tipologia.png"), width = 2400, height = 1000, res = 200)
par(mfrow = c(1, 3), mar = c(4.5, 11, 3, 1), oma = c(2.5, 0, 0, 0))
for (tp in 1:3) {
  d <- AGR[AGR$unidad == paste0("tipologia_", tp), ]
  d[, c("m", "mi", "ms")] <- d[, c("cambio_mxn", "mxn_inf", "mxn_sup")] / 1e6
  forest(d, "m", "mi", "ms", "millones de pesos de 2025 por año", NOM_T[[as.character(tp)]])
}
par(fig = c(0, 1, 0, 1), oma = c(0, 0, 0, 0), mar = c(0, 0, 0, 0), new = TRUE)
plot(0, 0, type = "n", bty = "n", xaxt = "n", yaxt = "n", xlab = "", ylab = "")
legend("bottom", horiz = TRUE, bty = "n", cex = 0.8, col = COLV, pch = 19, lwd = 2,
       legend = sapply(VAR, `[[`, "nombre"))
invisible(dev.off())
cat("listo\n")
