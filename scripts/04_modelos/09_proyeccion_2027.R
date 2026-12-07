# Proyección para 2027 (Fase 4, extra pedido por Arturo)
#
# No es un pronóstico del clima de 2027 (no se proyecta clima propio, PRD). Extrapola:
# 1. Clima esperado: la tendencia lineal 2003-2025 de cada variable de la regresión, común a los municipios
#    (efectos de municipio, error Driscoll-Kraay), llevada de 2022 (centro del periodo base 2019-2025, G8) a
#    2027: delta = 5 x pendiente.
# 2. Línea 1, cambio del rendimiento medio por esa tendencia: modelos A y B de la etapa 6 (G6). Incertidumbre
#    por simulación (10,000 sorteos de los coeficientes y de las pendientes; las pendientes se sortean
#    independientes entre sí).
# 3. Variabilidad del año: 2027 puede ser un año bueno o malo. Banda de 80% con la distribución histórica del
#    rendimiento del estado sobre el promedio de sus 5 años anteriores, con los periodos de G14:
#    2006-2025 (principal), 2006-2018 (años de roya) y 2019-2025 (después de la roya).
# 4. Línea 2, mala cosecha en 2027: probabilidad por municipio con los periodos de G14, movida con los momios
#    de L2 por la tendencia del clima de primavera (rango L3 a L2, G7), número esperado de municipios con mala
#    cosecha y pérdida esperada en pesos (severidad y valor base como en 06).
# Superficie y precio fijos en el promedio 2019-2025 (pesos de 2025). Sensibilidad: partir del nivel de 2025.
#
# Salidas: outputs/fase4/proyeccion_2027_*.csv y proyeccion_2027_resumen.json.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/09_proyeccion_2027.R (después de 04, 05 y 06).

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(fixest); library(MASS); library(jsonlite) })
set.seed(20271)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
r3 <- function(x) round(x, 3)
setFixest_notes(FALSE)
ANIO <- 2027; CENTRO_BASE <- 2022; H <- ANIO - CENTRO_BASE
NSIM <- 10000
PERIODOS <- list("2006-2025 (principal)" = 2006:2025, "2006-2018 (años de roya)" = 2006:2018,
                 "2019-2025 (después de la roya)" = 2019:2025)
X <- c("ppt_anual", "tmax_media_anual", "tmin_media_anual", "ppt_prim", "tmax_max_prim", "tmin_min_prim")
VAR <- list(A = list(nombre = "A: modelo final, extremos de primavera", archivo = "regresion_final_coef_vcov.csv",
                     vars = c("ppt_anual", "ppt_prim", "tmax_max_prim", "tmin_min_prim")),
            B = list(nombre = "B: M6 sin efectos de año, todas las temperaturas", archivo = "regresion_m6_coef_vcov.csv",
                     vars = X))
lee_cv <- function(f) {
  x <- read.csv(file.path(out, f), check.names = FALSE, encoding = "UTF-8")
  list(b = setNames(x$coef, x$variable), V = `rownames<-`(as.matrix(x[, x$variable]), x$variable))
}

P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
T <- read.csv(file.path(raiz, "data/processed/tipologias_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
base <- read.csv(file.path(out, "escenarios_base_municipio.csv"), colClasses = c(cvegeo = "character"), encoding = "UTF-8")
NOM_T <- tapply(T$nombre_tipologia, T$tipologia, `[`, 1)

# ------------------------------------------------------------------ 1. tendencia del clima
TEND <- do.call(rbind, lapply(X, function(v) {
  m <- feols(as.formula(paste(v, "~ anio | cvegeo")), data = P, panel.id = ~cvegeo + anio, vcov = DK(2) ~ anio)
  data.frame(variable = v, pendiente_anual = coef(m)[["anio"]], ee = se(m)[["anio"]], p = pvalue(m)[["anio"]],
             delta_2027 = H * coef(m)[["anio"]], delta_inf = H * (coef(m)[["anio"]] - 1.96 * se(m)[["anio"]]),
             delta_sup = H * (coef(m)[["anio"]] + 1.96 * se(m)[["anio"]]), media_base = mean(P[[v]][P$anio %in% 2019:2025]))
}))
TEND$delta_pct_de_la_media <- 100 * TEND$delta_2027 / TEND$media_base
DELTA <- setNames(TEND$delta_2027, TEND$variable); SE_D <- setNames(H * TEND$ee, TEND$variable)

# ------------------------------------------------------------------ 2. línea 1: cambio del rendimiento medio
sim_d <- sapply(X, function(v) rnorm(NSIM, DELTA[[v]], SE_D[[v]]))
L1 <- do.call(rbind, lapply(names(VAR), function(k) {
  v <- VAR[[k]]; cv <- lee_cv(v$archivo); vs <- v$vars
  sb <- mvrnorm(NSIM, cv$b[vs], cv$V[vs, vs])
  e_sim <- rowSums(sb * sim_d[, vs]); e0 <- sum(cv$b[vs] * DELTA[vs])
  pct <- 100 * (exp(e0) - 1); q <- 100 * (exp(quantile(e_sim, c(0.025, 0.975))) - 1)
  data.frame(variante = k, nombre = v$nombre, cambio_pct = pct, pct_inf = q[[1]], pct_sup = q[[2]],
             prod_2027_t = sum(base$prod_t) * (1 + pct / 100), cambio_t = sum(base$prod_t) * pct / 100,
             cambio_mill_mxn = sum(base$valor_mxn) * pct / 100 / 1e6,
             cambio_mill_mxn_inf = sum(base$valor_mxn) * q[[1]] / 100 / 1e6,
             cambio_mill_mxn_sup = sum(base$valor_mxn) * q[[2]] / 100 / 1e6)
}))

# sensibilidad: partir del nivel de 2025 (la producción venía recuperándose de la roya: 217 mil t en 2019 y
# 267 mil t en 2025), con 2 años de tendencia en lugar de 5
P25 <- P[P$anio == 2025, ]; prod25 <- sum(P25$produccion_mod_t, na.rm = TRUE)
precio_medio <- sum(base$valor_mxn) / sum(base$prod_t)
L1$prod_2025_t <- prod25
L1$cambio_pct_desde_2025 <- sapply(L1$variante, function(k) { cv <- lee_cv(VAR[[k]]$archivo); vs <- VAR[[k]]$vars
  100 * (exp(sum(cv$b[vs] * (2 / H) * DELTA[vs])) - 1) })
L1$prod_2027_desde_2025_t <- prod25 * (1 + L1$cambio_pct_desde_2025 / 100)
L1$valor_2027_desde_2025_mill <- L1$prod_2027_desde_2025_t * precio_medio / 1e6

# ------------------------------------------------------------------ 3. variabilidad del año (banda de 80 %)
E <- aggregate(cbind(produccion_mod_t, cosechada_mod_ha) ~ anio, data = P, FUN = sum)
E$rend <- E$produccion_mod_t / E$cosechada_mod_ha
E$base5 <- sapply(seq_len(nrow(E)), function(i) if (i > 5) mean(E$rend[(i - 5):(i - 1)]) else NA)
E$razon <- E$rend / E$base5
BANDA <- do.call(rbind, lapply(names(PERIODOS), function(pn) {
  r <- E$razon[E$anio %in% PERIODOS[[pn]] & !is.na(E$razon)]
  q <- quantile(r, c(0.1, 0.5, 0.9))
  do.call(rbind, lapply(names(VAR), function(k) {
    c0 <- L1$prod_2027_t[L1$variante == k]
    data.frame(periodo = pn, variante = k, anios = length(r), razon_p10 = q[[1]], razon_p50 = q[[2]], razon_p90 = q[[3]],
               prod_2027_p10 = c0 * q[[1]], prod_2027_p50 = c0 * q[[2]], prod_2027_p90 = c0 * q[[3]],
               valor_2027_p10_mill = c0 * q[[1]] * sum(base$valor_mxn) / sum(base$prod_t) / 1e6,
               valor_2027_p50_mill = c0 * q[[2]] * sum(base$valor_mxn) / sum(base$prod_t) / 1e6,
               valor_2027_p90_mill = c0 * q[[3]] * sum(base$valor_mxn) / sum(base$prod_t) / 1e6)
  }))
}))

# ------------------------------------------------------------------ 4. línea 2: mala cosecha en 2027
L2 <- lee_cv("logistica_L2_coef_vcov.csv")
AN <- c("an_ppt_prim", "an_tmax_max_prim", "an_tmin_min_prim")
dL2 <- c(an_ppt_prim = DELTA[["ppt_prim"]] / 100, an_tmax_max_prim = DELTA[["tmax_max_prim"]],
         an_tmin_min_prim = DELTA[["tmin_min_prim"]])
deta <- sum(L2$b[AN] * dL2)
sim_eta <- rowSums(mvrnorm(NSIM, L2$b[AN], L2$V[AN, AN]) *
                   cbind(sim_d[, "ppt_prim"] / 100, sim_d[, "tmax_max_prim"], sim_d[, "tmin_min_prim"]))
Hh <- P[P$anio >= 2006 & !is.na(P$mala_15) & !is.na(P$rendimiento_t_ha), ]
Hh$caida <- pmax(0, 1 - Hh$rendimiento_t_ha / Hh$base_movil5)
Hh <- merge(Hh, T[, c("cvegeo", "tipologia")], by = "cvegeo")
sev_tip <- tapply(Hh$caida[Hh$mala_15 == 1], Hh$tipologia[Hh$mala_15 == 1], mean)
LINEA2 <- list(); MUN2 <- NULL
for (pn in names(PERIODOS)) {
  h <- Hh[Hh$anio %in% PERIODOS[[pn]], ]
  pr <- as.numeric(tapply(h$mala_15, h$cvegeo, mean)[base$cvegeo]); pr[is.na(pr)] <- 0
  sv <- as.numeric(tapply(h$caida[h$mala_15 == 1], h$cvegeo[h$mala_15 == 1], mean)[base$cvegeo])
  sv[is.na(sv)] <- sev_tip[as.character(base$tipologia[is.na(sv)])]
  W <- sv * base$valor_mxn
  p2 <- plogis(qlogis(pr) + deta)
  perd_sim <- sapply(sim_eta, function(de) sum(plogis(qlogis(pr) + de) * W))
  n_sim <- sapply(sim_eta, function(de) sum(plogis(qlogis(pr) + de)))
  for (gn in c("Veracruz", 1:3)) {
    i <- if (gn == "Veracruz") rep(TRUE, nrow(base)) else base$tipologia == gn
    LINEA2[[paste(pn, gn)]] <- data.frame(periodo = pn, unidad = if (gn == "Veracruz") "Veracruz" else NOM_T[[gn]],
      municipios = sum(i), n_malas_esperadas_L3 = sum(pr[i]), n_malas_esperadas_L2 = sum(p2[i]),
      perdida_L3_mill = sum(pr[i] * W[i]) / 1e6, perdida_L2_mill = sum(p2[i] * W[i]) / 1e6,
      perdida_L2_inf = if (gn == "Veracruz") quantile(perd_sim, 0.025) / 1e6 else NA,
      perdida_L2_sup = if (gn == "Veracruz") quantile(perd_sim, 0.975) / 1e6 else NA,
      n_L2_inf = if (gn == "Veracruz") quantile(n_sim, 0.025) else NA,
      n_L2_sup = if (gn == "Veracruz") quantile(n_sim, 0.975) else NA, row.names = NULL)
  }
  if (pn == names(PERIODOS)[1]) MUN2 <- data.frame(cvegeo = base$cvegeo, municipio = base$municipio,
    tipologia = base$tipologia, prob_L3 = pr, prob_L2 = p2, severidad = sv, perdida_esperada_L3_mxn = pr * W,
    perdida_esperada_L2_mxn = p2 * W)
}
LINEA2 <- do.call(rbind, LINEA2); rownames(LINEA2) <- NULL
MUN2 <- MUN2[order(-MUN2$prob_L2), ]

# ------------------------------------------------------------------ salidas
wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(TEND, "proyeccion_2027_tendencia_clima.csv")
wcsv(L1, "proyeccion_2027_linea1.csv")
wcsv(BANDA, "proyeccion_2027_banda.csv")
wcsv(E, "proyeccion_2027_rendimiento_estado.csv")
wcsv(LINEA2, "proyeccion_2027_linea2.csv")
wcsv(MUN2, "proyeccion_2027_municipios_riesgo.csv")
RES <- list(
  supuestos = list(anio = ANIO, centro_base = CENTRO_BASE, horizonte_anios = H, superficie_y_precio = "fijos 2019-2025",
                   simulaciones = NSIM, periodos = names(PERIODOS)),
  base = list(produccion_t = round(sum(base$prod_t)), valor_mill = r3(sum(base$valor_mxn) / 1e6)),
  tendencia = lapply(split(TEND, TEND$variable), function(d) list(pendiente_anual = signif(d$pendiente_anual, 3),
    p = signif(d$p, 3), delta_2027 = r3(d$delta_2027), ic95 = r3(c(d$delta_inf, d$delta_sup)))),
  linea1 = lapply(split(L1, L1$variante), function(d) list(cambio_pct = r3(c(d$cambio_pct, d$pct_inf, d$pct_sup)),
    prod_2027_t = round(d$prod_2027_t), cambio_mill_mxn = r3(d$cambio_mill_mxn),
    desde_2025 = list(cambio_pct = r3(d$cambio_pct_desde_2025), prod_2027_t = round(d$prod_2027_desde_2025_t)))),
  banda_80 = lapply(split(BANDA, paste(BANDA$periodo, BANDA$variante)), function(d) list(
    prod_t = round(c(p10 = d$prod_2027_p10, p50 = d$prod_2027_p50, p90 = d$prod_2027_p90)),
    valor_mill = r3(c(p10 = d$valor_2027_p10_mill, p50 = d$valor_2027_p50_mill, p90 = d$valor_2027_p90_mill)))),
  linea2 = lapply(split(LINEA2[LINEA2$unidad == "Veracruz", ], LINEA2$periodo[LINEA2$unidad == "Veracruz"]), function(d) list(
    n_malas = r3(c(L3 = d$n_malas_esperadas_L3, L2 = d$n_malas_esperadas_L2, L2_inf = d$n_L2_inf, L2_sup = d$n_L2_sup)),
    perdida_mill = r3(c(L3 = d$perdida_L3_mill, L2 = d$perdida_L2_mill, L2_inf = d$perdida_L2_inf, L2_sup = d$perdida_L2_sup)))),
  top10_riesgo = head(MUN2$municipio, 10))
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "proyeccion_2027_resumen.json"), useBytes = TRUE)
cat("listo\n")
