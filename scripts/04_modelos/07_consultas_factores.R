# Consultas de interpretación y factores asociados al rendimiento entre municipios (Fase 4, extra)
#
# 1. Rankings: qué municipio produce más y menos y cuál tiene mejores y peores rendimientos, en el periodo
#    base 2019-2025 (G8) y en toda la serie 2003-2025. Rendimiento del periodo = suma de producción / suma de
#    superficie cosechada (pondera por los años grandes). Como hay municipios con muy poca superficie, el
#    ranking de rendimiento se repite con los que cosechan al menos 100 ha.
# 2. Producción = superficie x rendimiento: qué parte de la diferencia de producción entre municipios viene de
#    la superficie y qué parte del rendimiento (descomposición de la varianza de ln(producción)).
# 3. Factores asociados al rendimiento ENTRE municipios: ln(rendimiento 2003-2025) contra los 8 factores de la
#    etapa 1 estandarizados (1 = una desviación estándar entre municipios). MCO con errores HC3 y, por los
#    atípicos (D3), regresión robusta MM. Es una asociación de corte transversal (99 municipios), no causal:
#    complementa a la regresión de panel de la etapa 4, que solo mide el clima DENTRO de cada municipio.
# 2b. Brecha de rendimiento contra el percentil 75 de la tipología (t y pesos).
# 4. Perfil de los 10 municipios de mejor y peor rendimiento (con al menos 100 ha) en las variables originales.
#
# Salidas: outputs/fase4/consultas_*.csv, consultas_resumen.json, figura fig_14.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/07_consultas_factores.R (después de 01 y 02).

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(sandwich); library(lmtest); library(robustbase); library(jsonlite) })
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
r3 <- function(x) round(x, 3)
BASE <- 2019:2025
MIN_HA <- 100
TOP <- 5

P <- read.csv(file.path(raiz, "data/processed/panel_modelado_municipio_anio.csv"),
              colClasses = c(cvegeo = "character"), encoding = "UTF-8")
C <- read.csv(file.path(raiz, "data/processed/corte_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
F <- read.csv(file.path(raiz, "data/processed/factores_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
T <- read.csv(file.path(raiz, "data/processed/tipologias_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
NOM <- read.csv(file.path(out, "pca_factores_nombres.csv"), encoding = "UTF-8")
FAC <- NOM$columna; NOMF <- setNames(NOM$nombre, NOM$columna)

# ------------------------------------------------------------------ 1. tabla por municipio y rankings
resume <- function(d, suf) {
  g <- split(d, d$cvegeo)
  data.frame(cvegeo = names(g),
             prod_t = sapply(g, function(x) mean(x$produccion_mod_t, na.rm = TRUE)),
             cosechada_ha = sapply(g, function(x) mean(x$cosechada_mod_ha, na.rm = TRUE)),
             rend_t_ha = sapply(g, function(x) sum(x$produccion_mod_t, na.rm = TRUE) / sum(x$cosechada_mod_ha, na.rm = TRUE))) |>
    setNames(c("cvegeo", paste0(c("prod_t_", "cosechada_ha_", "rend_t_ha_"), suf)))
}
M <- merge(resume(P[P$anio %in% BASE, ], "2019_2025"), resume(P, "2003_2025"), by = "cvegeo")
M <- merge(T[, c("cvegeo", "municipio", "nomddr", "tipologia", "nombre_tipologia")], M, by = "cvegeo")
M <- merge(M, C[, c("cvegeo", "geo_alt_cafe_media_m", "tmax_media_anual", "tmin_media_anual", "ppt_anual",
                    "ca22_cafe_sup_media_up_ha", "ca22_pct_asistencia_tecnica", "ca22_pct_fertilizantes",
                    "ca22_pct_podas", "ca22_pct_semilla_mejorada", "ca22_pct_prod_indigena", "imm2020_im",
                    "ca22_pct_perd_enfermedad", "ca22_pct_prob_intermediarios", "cv_rend", "tasa_mala_15")], by = "cvegeo")
tot <- sum(M$prod_t_2019_2025)
M$pct_produccion_estado <- 100 * M$prod_t_2019_2025 / tot
M$rank_prod <- rank(-M$prod_t_2019_2025); M$rank_rend <- rank(-M$rend_t_ha_2019_2025)
M <- M[order(M$rank_prod), ]

cols <- c("municipio", "nombre_tipologia", "prod_t_2019_2025", "prod_t_2003_2025", "pct_produccion_estado", "cosechada_ha_2019_2025",
          "rend_t_ha_2019_2025", "rend_t_ha_2003_2025", "geo_alt_cafe_media_m")
ranking <- function(d, var, n, alto = TRUE, nombre) {
  o <- order(d[[var]], decreasing = alto)[seq_len(n)]
  data.frame(consulta = nombre, posicion = seq_len(n), d[o, cols], row.names = NULL)
}
grandes <- M[M$cosechada_ha_2019_2025 >= MIN_HA, ]
RK <- rbind(
  ranking(M, "prod_t_2019_2025", TOP, TRUE, "produce más (2019-2025)"),
  ranking(M, "prod_t_2019_2025", TOP, FALSE, "produce menos (2019-2025)"),
  ranking(M, "rend_t_ha_2019_2025", TOP, TRUE, "mejor rendimiento (2019-2025)"),
  ranking(M, "rend_t_ha_2019_2025", TOP, FALSE, "peor rendimiento (2019-2025)"),
  ranking(grandes, "rend_t_ha_2019_2025", TOP, TRUE, sprintf("mejor rendimiento, %d ha o más", MIN_HA)),
  ranking(grandes, "rend_t_ha_2019_2025", TOP, FALSE, sprintf("peor rendimiento, %d ha o más", MIN_HA)),
  ranking(M, "prod_t_2003_2025", TOP, TRUE, "produce más (2003-2025)"),
  ranking(M, "rend_t_ha_2003_2025", TOP, TRUE, "mejor rendimiento (2003-2025)"),
  ranking(M, "rend_t_ha_2003_2025", TOP, FALSE, "peor rendimiento (2003-2025)"))

# concentración de la producción
o <- order(M$prod_t_2019_2025, decreasing = TRUE)
CONC <- list(top5 = 100 * sum(M$prod_t_2019_2025[o[1:5]]) / tot, top10 = 100 * sum(M$prod_t_2019_2025[o[1:10]]) / tot,
             municipios_80pct = which(cumsum(M$prod_t_2019_2025[o]) / tot >= 0.8)[1],
             municipios_menos_100ha = sum(M$cosechada_ha_2019_2025 < MIN_HA))

# brecha de rendimiento: cuánto más se produciría si cada municipio llegara al percentil 75 del rendimiento
# 2019-2025 de su tipología, con su misma superficie (techo alcanzable con el clima y el contexto de su grupo)
base6 <- read.csv(file.path(out, "escenarios_base_municipio.csv"), colClasses = c(cvegeo = "character"), encoding = "UTF-8")
M$precio_t <- base6$precio_t[match(M$cvegeo, base6$cvegeo)]
p75 <- tapply(M$rend_t_ha_2019_2025, M$tipologia, quantile, 0.75)
M$rend_p75_tipologia <- p75[as.character(M$tipologia)]
M$brecha_t <- pmax(0, M$rend_p75_tipologia - M$rend_t_ha_2019_2025) * M$cosechada_ha_2019_2025
M$brecha_mxn <- M$brecha_t * M$precio_t
BRECHA <- do.call(rbind, lapply(split(M, M$nombre_tipologia), function(d) data.frame(tipologia = d$nombre_tipologia[1],
  rend_p75 = d$rend_p75_tipologia[1], brecha_t = sum(d$brecha_t), brecha_mill_mxn = sum(d$brecha_mxn) / 1e6,
  pct_de_su_produccion = 100 * sum(d$brecha_t) / sum(d$prod_t_2019_2025))))
BRECHA <- rbind(BRECHA, data.frame(tipologia = "Veracruz", rend_p75 = NA, brecha_t = sum(M$brecha_t),
  brecha_mill_mxn = sum(M$brecha_mxn) / 1e6, pct_de_su_produccion = 100 * sum(M$brecha_t) / tot))
TOPB <- M[order(-M$brecha_mxn), c("municipio", "nombre_tipologia", "rend_t_ha_2019_2025", "rend_p75_tipologia",
                                   "cosechada_ha_2019_2025", "brecha_t", "brecha_mxn")][1:10, ]

# ------------------------------------------------------------------ 2. producción = superficie x rendimiento
lp <- log(M$prod_t_2019_2025); la <- log(M$cosechada_ha_2019_2025); lr <- log(M$rend_t_ha_2019_2025)
DESC <- list(var_ln_prod = var(lp), parte_superficie = (var(la) + cov(la, lr)) / var(lp),
             parte_rendimiento = (var(lr) + cov(la, lr)) / var(lp), cor_superficie_rendimiento = cor(la, lr))

# ------------------------------------------------------------------ 3. factores asociados al rendimiento
D <- merge(M[, c("cvegeo", "rend_t_ha_2003_2025", "tipologia")], F[, c("cvegeo", FAC)], by = "cvegeo")
for (v in FAC) D[[v]] <- as.numeric(scale(D[[v]]))
D$ln_rend <- log(D$rend_t_ha_2003_2025)
fo <- as.formula(paste("ln_rend ~", paste(FAC, collapse = " + ")))
m_ols <- lm(fo, data = D)
ct <- coeftest(m_ols, vcov = vcovHC(m_ols, type = "HC3"))
m_mm <- lmrob(fo, data = D, setting = "KS2014")
cm <- summary(m_mm)$coefficients
FT <- data.frame(factor = FAC, nombre = NOMF[FAC],
                 coef_mco = ct[FAC, 1], ee_hc3 = ct[FAC, 2], p_mco = ct[FAC, 4],
                 efecto_pct = 100 * (exp(ct[FAC, 1]) - 1),
                 efecto_inf = 100 * (exp(ct[FAC, 1] - 1.96 * ct[FAC, 2]) - 1),
                 efecto_sup = 100 * (exp(ct[FAC, 1] + 1.96 * ct[FAC, 2]) - 1),
                 coef_mm = cm[FAC, 1], p_mm = cm[FAC, 4], efecto_pct_mm = 100 * (exp(cm[FAC, 1]) - 1), row.names = NULL)
FT$p_holm <- p.adjust(FT$p_mco, "holm")
FT$consistente <- sign(FT$coef_mco) == sign(FT$coef_mm) & FT$p_mco < 0.05 & FT$p_mm < 0.05
FT <- FT[order(FT$p_mco), ]
# importancia relativa: R² que se pierde al quitar cada factor (los factores están correlacionados)
r2 <- summary(m_ols)$r.squared
FT$r2_parcial_perdido <- sapply(FT$factor, function(v)
  r2 - summary(lm(as.formula(paste("ln_rend ~", paste(setdiff(FAC, v), collapse = " + "))), data = D))$r.squared)

# ------------------------------------------------------------------ 4. perfil de los mejores y peores
VARS_P <- c(rend_t_ha_2019_2025 = "Rendimiento 2019-2025 (t/ha)", geo_alt_cafe_media_m = "Altitud cafetalera (m)",
            tmax_media_anual = "Tmax media anual (°C)", ppt_anual = "Lluvia anual (mm)",
            ca22_cafe_sup_media_up_ha = "Superficie media por unidad (ha)",
            ca22_pct_asistencia_tecnica = "% con asistencia técnica", ca22_pct_fertilizantes = "% usa fertilizantes",
            ca22_pct_podas = "% hace podas", ca22_pct_semilla_mejorada = "% semilla mejorada",
            ca22_pct_prod_indigena = "% productores indígenas", imm2020_im = "Índice de marginación 2020",
            ca22_pct_perd_enfermedad = "% con pérdidas por enfermedad", ca22_pct_prob_intermediarios = "% con problemas de intermediarios",
            cv_rend = "Coef. de variación del rendimiento", tasa_mala_15 = "Tasa de mala cosecha")
og <- order(grandes$rend_t_ha_2019_2025, decreasing = TRUE)
mej <- grandes[og[1:10], ]; peo <- grandes[rev(og)[1:10], ]
PERF <- data.frame(variable = names(VARS_P), etiqueta = VARS_P,
                   mejores_10 = sapply(names(VARS_P), function(v) median(mej[[v]], na.rm = TRUE)),
                   peores_10 = sapply(names(VARS_P), function(v) median(peo[[v]], na.rm = TRUE)),
                   todos = sapply(names(VARS_P), function(v) median(M[[v]], na.rm = TRUE)),
                   p_wilcoxon = sapply(names(VARS_P), function(v) suppressWarnings(wilcox.test(mej[[v]], peo[[v]])$p.value)),
                   row.names = NULL)
TIP_MEJ <- table(factor(mej$nombre_tipologia, levels = unique(T$nombre_tipologia)))
TIP_PEO <- table(factor(peo$nombre_tipologia, levels = unique(T$nombre_tipologia)))

# ------------------------------------------------------------------ salidas
wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(M, "consultas_municipios.csv")
wcsv(RK, "consultas_rankings.csv")
wcsv(FT, "consultas_factores_rendimiento.csv")
wcsv(PERF, "consultas_perfil_mejores_peores.csv")
wcsv(BRECHA, "consultas_brecha_tipologia.csv")
wcsv(TOPB, "consultas_brecha_top10.csv")
RES <- list(
  periodo_base = range(BASE), produccion_estado_t = round(tot), concentracion = lapply(CONC, r3),
  descomposicion_produccion = lapply(DESC, r3),
  brecha_p75 = lapply(split(BRECHA, BRECHA$tipologia), function(d) lapply(d[, -1], r3)),
  brecha_top10 = lapply(seq_len(nrow(TOPB)), function(i) list(municipio = TOPB$municipio[i],
    rend = r3(TOPB$rend_t_ha_2019_2025[i]), meta = r3(TOPB$rend_p75_tipologia[i]), brecha_t = round(TOPB$brecha_t[i]),
    brecha_mill_mxn = r3(TOPB$brecha_mxn[i] / 1e6))),
  rankings = lapply(split(RK, RK$consulta), function(d) lapply(seq_len(nrow(d)), function(i) list(
    municipio = d$municipio[i], tipologia = d$nombre_tipologia[i], prod_t = round(d$prod_t_2019_2025[i]),
    pct_estado = r3(d$pct_produccion_estado[i]), ha = round(d$cosechada_ha_2019_2025[i]),
    rend_2019_2025 = r3(d$rend_t_ha_2019_2025[i]), rend_2003_2025 = r3(d$rend_t_ha_2003_2025[i])))),
  factores = list(n = nrow(D), r2 = r3(r2), r2_ajustada = r3(summary(m_ols)$adj.r.squared),
                  tabla = lapply(split(FT, FT$factor), function(d) list(nombre = d$nombre, efecto_pct = r3(d$efecto_pct),
                    ic95 = r3(c(d$efecto_inf, d$efecto_sup)), p = signif(d$p_mco, 3), p_holm = signif(d$p_holm, 3),
                    efecto_pct_mm = r3(d$efecto_pct_mm), p_mm = signif(d$p_mm, 3), consistente = d$consistente))),
  mejores_10 = mej$municipio, peores_10 = peo$municipio,
  tipologias_mejores = as.list(TIP_MEJ), tipologias_peores = as.list(TIP_PEO))
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "consultas_resumen.json"), useBytes = TRUE)

# ------------------------------------------------------------------ figura: efectos de los factores
png(file.path(out, "figuras", "fig_14_factores_rendimiento.png"), width = 2000, height = 1100, res = 200)
par(mar = c(4.5, 17, 3, 1))
d <- FT[order(FT$efecto_pct), ]; y <- seq_len(nrow(d))
col <- ifelse(d$consistente, "#1f4e79", "grey55")
plot(d$efecto_pct, y, xlim = range(0, d$efecto_inf, d$efecto_sup), pch = 19, col = col, yaxt = "n", ylab = "",
     xlab = "% de cambio en el rendimiento por una desviación estándar del factor",
     main = "Factores asociados al rendimiento entre municipios (2003-2025)", cex.main = 0.95)
segments(d$efecto_inf, y, d$efecto_sup, y, col = col, lwd = 2)
axis(2, at = y, labels = d$nombre, las = 1, cex.axis = 0.8); abline(v = 0, lty = 3, col = "grey40")
legend("bottomright", bty = "n", cex = 0.75, pch = 19, col = c("#1f4e79", "grey55"),
       legend = c("p < 0.05 con MCO y con MM", "no consistente"))
invisible(dev.off())
cat("listo\n")
