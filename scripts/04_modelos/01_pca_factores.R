# PCA y análisis de factores por bloque (Fase 4, etapa 1 del PRD)
#
# Lee data/processed/corte_municipio.csv (99 municipios) y outputs/fase3/kmo_msa_por_variable.csv,
# y trabaja los tres bloques de la decisión F4 (estructural, social y clima) con las variables que
# pasaron el filtro de la Fase 3 (las que tienen msa_final), estandarizadas.
#
# Por bloque:
#   1. Número de factores: criterio de Kaiser (autovalor > 1), sedimentación, análisis paralelo
#      (componentes y factores, percentil 95 de 1,000 matrices aleatorias) y MAP de Velicer.
#      Regla: el k que dan más criterios; si hay empate, el análisis paralelo de componentes (Horn).
#      K_FIJO permite fijarlo a mano.
#   2. PCA sin rotar (prcomp): autovalores, varianza explicada y cargas de los k componentes.
#   3. Análisis de factores con mínimos residuos (no supone normalidad, que no se cumple, Fase 3)
#      con varimax y con promax. Se elige promax si alguna correlación entre factores es
#      |phi| >= 0.32 (Tabachnick y Fidell); si no, varimax.
#   4. Comunalidades, cargas salientes (|carga| >= 0.40), cargas cruzadas e índices de ajuste.
#   5. Sensibilidad de la solución elegida (congruencia de Tucker con la principal): correlación de
#      Spearman y sin los atípicos multivariados del bloque (F5, outputs/fase3/mahalanobis_robusta.csv).
#   6. Puntajes por municipio: factores con el método de ten Berge (respeta la correlación entre
#      factores) y componentes estandarizados.
#
# Salidas: outputs/fase4/pca_factores_*.csv, pca_factores_resumen.json,
#          outputs/fase4/figuras/fig_01_sedimentacion_paralelo.png y
#          data/processed/factores_municipio.csv.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/01_pca_factores.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))   # ver 03_supuestos/instalar_paquetes.R
suppressPackageStartupMessages({ library(psych); library(GPArotation); library(jsonlite) })
set.seed(20261204)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
dir.create(file.path(out, "figuras"), showWarnings = FALSE, recursive = TRUE)
r3 <- function(x) round(x, 3)

BLOQUES <- c("estructural", "social", "clima")
PREFIJO <- c(estructural = "est", social = "soc", clima = "cli")
K_FIJO <- c(estructural = NA, social = NA, clima = NA)   # NA = regla de mayoría de criterios
N_ITER <- 1000
CARGA_MIN <- 0.40
PHI_OBLICUA <- 0.32
# Nombres aprobados por Arturo (sesión 6) para la solución de abajo. Si cambian los datos y el k o el
# orden de los factores ya no coincide, revisar las cargas antes de reutilizarlos.
NOMBRES <- list(
  estructural = c(F1 = "Tecnificación y asistencia técnica", F2 = "Insumos químicos y crédito",
                  F3 = "Manejo del cafetal y presión de mercado"),
  social = c(F1 = "Población indígena y rezago", F2 = "Urbanización y escolaridad"),
  clima = c(F1 = "Disponibilidad de agua", F2 = "Altitud y frescura", F3 = "Variabilidad climática"))
CASI_HEYWOOD <- 0.995   # comunalidad a partir de la cual se avisa (Heywood si pasa de 1)

K <- read.csv(file.path(raiz, "data/processed/corte_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
MSA <- read.csv(file.path(raiz, "outputs/fase3/kmo_msa_por_variable.csv"), encoding = "UTF-8")
MAHA <- read.csv(file.path(raiz, "outputs/fase3/mahalanobis_robusta.csv"), colClasses = c(cvegeo = "character"),
                 encoding = "UTF-8")

# Cada factor con su carga más grande (en valor absoluto) positiva; se refleja también en puntajes y phi.
orientar <- function(L) sign(apply(L, 2, function(x) x[which.max(abs(x))]))

# Congruencia de Tucker entre dos matrices de cargas, emparejando cada factor de A con el más parecido de B
congruencia <- function(A, B) {
  C <- abs(factor.congruence(A, B))
  apply(C, 1, max)
}

ajusta_fa <- function(R, k, rot, n) {
  f <- withCallingHandlers(fa(R, nfactors = k, rotate = rot, fm = "minres", n.obs = n, scores = "none"),
                           warning = function(w) invokeRestart("muffleWarning"))
  s <- orientar(unclass(f$loadings))
  L <- sweep(unclass(f$loadings), 2, s, `*`)
  phi <- if (is.null(f$Phi)) diag(k) else f$Phi * outer(s, s)
  list(f = f, L = L, phi = phi, s = s)
}

crit_tab <- list(); eig_tab <- list(); carga_tab <- list(); h2_tab <- list(); phi_tab <- list()
ajuste_tab <- list(); sens_tab <- list(); nombre_tab <- list(); RES <- list()
SC <- data.frame(cvegeo = K$cvegeo, municipio = K$municipio, nomddr = K$nomddr)
pa_graf <- list()

for (b in BLOQUES) {
  v <- MSA$variable[MSA$bloque == b & !is.na(MSA$msa_final)]
  Z <- scale(K[, v]); n <- nrow(Z); p <- ncol(Z)
  R <- cor(Z)
  kmo <- KMO(R); bart <- cortest.bartlett(R, n = n)

  # ---------------------------------------------------------------- 1. número de factores
  avisos_pa <- character(0)   # minres en matrices aleatorias da avisos de Heywood; se cuentan, no se muestran
  pa <- withCallingHandlers(fa.parallel(Z, fm = "minres", fa = "both", n.iter = N_ITER, quant = 0.95, plot = FALSE,
                                        error.bars = FALSE, show.legend = FALSE),
                            warning = function(w) { avisos_pa <<- c(avisos_pa, conditionMessage(w))
                                                    invokeRestart("muffleWarning") })
  ev <- eigen(R, symmetric = TRUE)$values
  map <- withCallingHandlers(vss(R, n = min(8, p - 2), fm = "minres", n.obs = n, plot = FALSE),
                             warning = function(w) invokeRestart("muffleWarning"))
  criterios <- c(kaiser = sum(ev > 1), paralelo_componentes = pa$ncomp, paralelo_factores = pa$nfact,
                 map_velicer = which.min(map$map))
  votos <- table(criterios)
  moda <- as.integer(names(votos)[votos == max(votos)])
  k_regla <- if (length(moda) == 1) moda else pa$ncomp
  k <- if (is.na(K_FIJO[[b]])) k_regla else K_FIJO[[b]]
  crit_tab[[b]] <- data.frame(bloque = b, variables = p, kmo = r3(kmo$MSA), bartlett_chi2 = r3(bart$chisq),
                              bartlett_gl = bart$df, bartlett_p = signif(bart$p.value, 3), t(criterios),
                              k_elegido = k, regla = if (!is.na(K_FIJO[[b]])) "fijado a mano" else if (length(moda) == 1)
                                "mayoría de criterios" else "empate: análisis paralelo de componentes")
  eig_tab[[b]] <- data.frame(bloque = b, orden = seq_len(p), autovalor = ev, var_prop = ev / p,
                             var_acum = cumsum(ev) / p, paralelo_pc_p95 = pa$pc.sim,
                             autovalor_fa = pa$fa.values, paralelo_fa_p95 = pa$fa.sim)
  pa_graf[[b]] <- list(ev = ev, sim = pa$pc.sim, evf = pa$fa.values, simf = pa$fa.sim, k = k)

  # ---------------------------------------------------------------- 2. PCA sin rotar
  pc <- prcomp(Z, center = FALSE, scale. = FALSE)
  Lpc <- pc$rotation[, 1:k, drop = FALSE] %*% diag(pc$sdev[1:k], k)
  s_pc <- orientar(Lpc)
  Lpc <- sweep(Lpc, 2, s_pc, `*`)
  colnames(Lpc) <- paste0("PC", 1:k)
  Spc <- scale(sweep(pc$x[, 1:k, drop = FALSE], 2, s_pc, `*`))   # puntajes estandarizados, misma orientación

  # ---------------------------------------------------------------- 3. factores varimax y promax
  sol <- list(varimax = ajusta_fa(R, k, "varimax", n), promax = ajusta_fa(R, k, "promax", n))
  phi_max <- if (k > 1) max(abs(sol$promax$phi[upper.tri(sol$promax$phi)])) else 0
  rot <- if (phi_max >= PHI_OBLICUA) "promax" else "varimax"

  for (r in names(sol)) {
    L <- sol[[r]]$L; colnames(L) <- paste0("F", 1:k)
    f <- sol[[r]]$f
    carga_tab[[paste(b, r)]] <- data.frame(bloque = b, metodo = r, variable = rep(v, k),
                                           factor = rep(colnames(L), each = p), carga = as.vector(L))
    h2_tab[[paste(b, r)]] <- data.frame(bloque = b, metodo = r, variable = v, comunalidad = f$communality,
                                        unicidad = f$uniquenesses, complejidad = f$complexity)
    ajuste_tab[[paste(b, r)]] <- data.frame(bloque = b, metodo = r, k = k,
                                            var_explicada = r3(sum(f$communality) / p),
                                            rmsr = r3(f$rms), tli = r3(f$TLI),
                                            rmsea = r3(if (is.null(f$RMSEA)) NA else f$RMSEA[1]),
                                            chi2 = r3(f$STATISTIC), gl = f$dof, p = signif(f$PVAL, 3),
                                            phi_max = if (r == "promax") r3(phi_max) else 0,
                                            elegida = r == rot)
    if (r == "promax" && k > 1) {
      ph <- sol$promax$phi; dimnames(ph) <- list(colnames(L), colnames(L))
      phi_tab[[b]] <- data.frame(bloque = b, as.data.frame(as.table(ph)))
    }
  }
  # PCA en la misma tabla de cargas
  carga_tab[[paste(b, "pca")]] <- data.frame(bloque = b, metodo = "pca", variable = rep(v, k),
                                             factor = rep(colnames(Lpc), each = p), carga = as.vector(Lpc))
  h2_tab[[paste(b, "pca")]] <- data.frame(bloque = b, metodo = "pca", variable = v, comunalidad = rowSums(Lpc^2),
                                          unicidad = 1 - rowSums(Lpc^2), complejidad = NA)

  # ---------------------------------------------------------------- 4. lectura de la solución elegida
  E <- sol[[rot]]; L <- E$L; colnames(L) <- paste0("F", 1:k); rownames(L) <- v
  salientes <- lapply(colnames(L), function(fc) {
    x <- L[abs(L[, fc]) >= CARGA_MIN, fc]; as.list(r3(x[order(-abs(x))]))
  })
  names(salientes) <- colnames(L)
  n_sal <- rowSums(abs(L) >= CARGA_MIN)
  h2 <- E$f$communality

  # ---------------------------------------------------------------- 5. sensibilidad
  atip <- MAHA$cvegeo[MAHA$bloque == b & MAHA$atipico]
  sin_atip <- !(K$cvegeo %in% atip)
  alternativas <- list(
    spearman = ajusta_fa(cor(K[, v], method = "spearman"), k, rot, n),
    sin_atipicos = ajusta_fa(cor(Z[sin_atip, ]), k, rot, sum(sin_atip)),
    otra_rotacion = sol[[setdiff(names(sol), rot)]],
    componentes = list(L = Lpc))
  for (a in names(alternativas)) {
    cg <- congruencia(L, alternativas[[a]]$L)
    sens_tab[[paste(b, a)]] <- data.frame(bloque = b, alternativa = a, factor = colnames(L), congruencia = r3(cg),
                                          n = if (a == "sin_atipicos") sum(sin_atip) else n)
  }

  # ---------------------------------------------------------------- 6. puntajes
  sf <- factor.scores(Z, E$f, method = "tenBerge")$scores
  sf <- sweep(sf, 2, E$s, `*`)
  colnames(sf) <- paste0(PREFIJO[[b]], "_F", 1:k)
  colnames(Spc) <- paste0(PREFIJO[[b]], "_PC", 1:k)
  SC <- cbind(SC, sf, Spc)
  nom <- if (length(NOMBRES[[b]]) == k) unname(NOMBRES[[b]]) else paste("Factor", 1:k, "(sin nombre)")
  nombre_tab[[b]] <- data.frame(columna = colnames(sf), bloque = b, factor = colnames(L), nombre = nom,
                                cargas_salientes = sapply(salientes, function(x)
                                  paste(sprintf("%s (%.2f)", names(x), unlist(x)), collapse = "; ")))

  RES[[b]] <- list(
    variables = v, n = n, kmo = r3(kmo$MSA), bartlett_p = signif(bart$p.value, 3),
    criterios = as.list(criterios), k = k,
    autovalores = r3(ev), var_acum_pca_k = r3(sum(ev[1:k]) / p),
    rotacion = rot, phi_max_promax = r3(phi_max),
    var_explicada_fa = r3(sum(h2) / p),
    comunalidad = list(min = r3(min(h2)), media = r3(mean(h2)), baja_0_3 = as.list(r3(h2[h2 < 0.3]))),
    heywood = any(h2 > 1), casi_heywood = as.list(r3(h2[h2 >= CASI_HEYWOOD])),
    avisos_paralelo = list(n = length(avisos_pa), tipos = unique(avisos_pa)),
    ajuste = list(rmsr = r3(E$f$rms), tli = r3(E$f$TLI), rmsea = r3(if (is.null(E$f$RMSEA)) NA else E$f$RMSEA[1])),
    cargas_salientes = salientes,
    sin_carga_saliente = v[n_sal == 0], carga_cruzada = v[n_sal > 1],
    congruencia_min = lapply(split(do.call(rbind, sens_tab[grep(paste0("^", b, " "), names(sens_tab))]),
                                   ~alternativa), function(d) min(d$congruencia)),
    atipicos_excluidos = length(atip),
    cor_puntajes = if (k > 1) r3(cor(sf)[upper.tri(diag(k))]) else NULL)
}

# ------------------------------------------------------------------ salidas
w <- function(x, f) write.csv(do.call(rbind, x), file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
w(crit_tab, "pca_factores_criterios.csv")
w(eig_tab, "pca_factores_autovalores.csv")
w(carga_tab, "pca_factores_cargas.csv")
w(h2_tab, "pca_factores_comunalidades.csv")
w(ajuste_tab, "pca_factores_ajuste.csv")
w(sens_tab, "pca_factores_sensibilidad.csv")
w(nombre_tab, "pca_factores_nombres.csv")
if (length(phi_tab)) w(phi_tab, "pca_factores_phi_promax.csv")
write.csv(SC, file.path(raiz, "data/processed/factores_municipio.csv"), row.names = FALSE, fileEncoding = "UTF-8")
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "pca_factores_resumen.json"), useBytes = TRUE)

# Figura: sedimentación con análisis paralelo, un panel por bloque
png(file.path(out, "figuras", "fig_01_sedimentacion_paralelo.png"), width = 2400, height = 850, res = 200)
par(mfrow = c(1, 3), mar = c(4.2, 4.2, 3, 1))
for (b in BLOQUES) {
  g <- pa_graf[[b]]; x <- seq_along(g$ev)
  plot(x, g$ev, type = "b", pch = 19, col = "#1f4e79", ylim = range(0, g$ev, g$sim),
       xlab = "Componente", ylab = "Autovalor", main = sprintf("%s (k = %d)", tools::toTitleCase(b), g$k))
  lines(x, g$sim, type = "b", pch = 1, lty = 2, col = "#c0504d")
  lines(x, g$evf, type = "b", pch = 17, col = "#2e7d32", cex = 0.8)
  lines(x, g$simf, lty = 3, col = "#2e7d32")
  abline(h = 1, col = "grey50", lty = 3)
  abline(v = g$k + 0.5, col = "grey70")
  if (b == BLOQUES[1]) legend("topright", bty = "n", cex = 0.85,
                              legend = c("Componentes (observado)", "Componentes (paralelo p95)",
                                         "Factores (observado)", "Factores (paralelo p95)", "Kaiser = 1"),
                              col = c("#1f4e79", "#c0504d", "#2e7d32", "#2e7d32", "grey50"),
                              pch = c(19, 1, 17, NA, NA), lty = c(1, 2, 1, 3, 3))
}
invisible(dev.off())
cat("listo\n")
