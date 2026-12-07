# Clustering de municipios cafetaleros (Fase 4, etapa 2 del PRD)
#
# Lee data/processed/factores_municipio.csv (puntajes de 01_pca_factores.R) y corte_municipio.csv.
# Entrada principal: los 8 puntajes factoriales (estructural 3, social 2, clima 3), estandarizados.
# El rendimiento y el riesgo NO entran: se usan para describir las tipologías (dónde se produce bien
# o mal) y así la tipología no repite la variable que se explica después. Entran solo como sensibilidad.
#
#   1. Ward (ward.D2, distancia euclidiana) y k-medias (kmeansruns, 50 arranques) para k = 2..8.
#   2. Índices por k: silueta media, Calinski-Harabasz, suma de cuadrados dentro y tamaño mínimo.
#   3. Estabilidad por bootstrap (fpc::clusterboot, 500 remuestras): Jaccard medio por cluster.
#   4. Regla para k (k-medias): la mayor silueta entre los k cuyos clusters tienen todos Jaccard >= 0.75
#      y al menos 5 municipios; si ninguno cumple, el de mayor Jaccard mínimo. K_FIJO lo fija a mano.
#   5. Sensibilidad (índice de Rand ajustado con la solución principal): Ward con el mismo k, sin los
#      atípicos multivariados del espacio de factores (MCD, F5), con componentes en lugar de factores,
#      con la superficie media por unidad y con las respuestas (rendimiento, variabilidad, mala cosecha).
#   6. Perfiles: medias de los factores, de variables originales clave y de las respuestas por
#      tipología, con Kruskal-Wallis. Las tipologías se numeran de mayor a menor rendimiento medio.
#
# Salidas: outputs/fase4/clustering_*.csv, clustering_resumen.json, figuras fig_02 a fig_04 y
#          data/processed/tipologias_municipio.csv.
# Ejecutar desde la raíz: Rscript scripts/04_modelos/02_clustering.R

if (dir.exists(".r_lib")) .libPaths(c(normalizePath(".r_lib"), .libPaths()))
suppressPackageStartupMessages({ library(cluster); library(fpc); library(mclust); library(robustbase)
  library(jsonlite) })
set.seed(20261204)
raiz <- normalizePath(".")
out <- file.path(raiz, "outputs", "fase4")
dir.create(file.path(out, "figuras"), showWarnings = FALSE, recursive = TRUE)
r3 <- function(x) round(x, 3)

KS <- 2:8
K_FIJO <- NA
B_BOOT <- 500
RUNS <- 50
JACCARD_MIN <- 0.75
TAM_MIN <- 5
# Nombres aprobados por Arturo (sesión 6) para k = 3; si cambia k o el perfil, revisarlos.
NOMBRES_TIPO <- c("Zona alta central", "Tierra baja tecnificada", "Sierra indígena de bajo manejo")

F <- read.csv(file.path(raiz, "data/processed/factores_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
K <- read.csv(file.path(raiz, "data/processed/corte_municipio.csv"), colClasses = c(cvegeo = "character"),
              encoding = "UTF-8")
NOM <- read.csv(file.path(out, "pca_factores_nombres.csv"), encoding = "UTF-8")
stopifnot(identical(F$cvegeo, K$cvegeo))
FAC <- NOM$columna
PCS <- grep("_PC[0-9]+$", names(F), value = TRUE)
X <- scale(F[, FAC])
D <- dist(X)
n <- nrow(X)

# ------------------------------------------------------------------ 1-3. índices y estabilidad por k
ward <- hclust(D, method = "ward.D2")
km <- function(Y, k) kmeansruns(Y, krange = k, runs = RUNS, criterion = "ch")$cluster
indices <- list(); jac <- list(); part <- list()
for (k in KS) {
  cb_km <- clusterboot(X, B = B_BOOT, bootmethod = "boot", clustermethod = kmeansCBI, krange = k,
                       runs = RUNS, criterion = "ch", count = FALSE, showplots = FALSE, seed = 20261204 + k)
  cb_wd <- clusterboot(X, B = B_BOOT, bootmethod = "boot", clustermethod = hclustCBI, method = "ward.D2",
                       k = k, count = FALSE, showplots = FALSE, seed = 20261204 + k)
  part[[as.character(k)]] <- list(kmedias = cb_km$partition, ward = cb_wd$partition)
  for (m in c("kmedias", "ward")) {
    cl <- part[[as.character(k)]][[m]]; cb <- if (m == "kmedias") cb_km else cb_wd
    indices[[paste(k, m)]] <- data.frame(
      k = k, metodo = m, silueta = mean(silhouette(cl, D)[, "sil_width"]), calinski_harabasz = calinhara(X, cl),
      wss = sum(sapply(split(as.data.frame(X), cl), function(d) sum(scale(d, scale = FALSE)^2))),
      tam_min = min(table(cl)), jaccard_min = min(cb$bootmean), jaccard_medio = mean(cb$bootmean),
      clusters_disueltos = sum(cb$bootbrd > B_BOOT / 2))
    jac[[paste(k, m)]] <- data.frame(k = k, metodo = m, cluster = seq_along(cb$bootmean), tam = as.vector(table(cl)),
                                     jaccard = cb$bootmean, disuelto = cb$bootbrd / B_BOOT)
  }
}
IND <- do.call(rbind, indices); JAC <- do.call(rbind, jac)
IND$ari_ward_kmedias <- NA
for (k in KS) IND$ari_ward_kmedias[IND$k == k] <- adjustedRandIndex(part[[as.character(k)]]$kmedias,
                                                                     part[[as.character(k)]]$ward)

# ------------------------------------------------------------------ 4. elección de k
ik <- IND[IND$metodo == "kmedias", ]
validos <- ik[ik$jaccard_min >= JACCARD_MIN & ik$tam_min >= TAM_MIN, ]
k_regla <- if (nrow(validos)) validos$k[which.max(validos$silueta)] else ik$k[which.max(ik$jaccard_min)]
regla <- if (nrow(validos)) "mayor silueta con Jaccard >= 0.75 y tamaño >= 5" else "mayor Jaccard mínimo (ninguno cumple)"
kk <- if (is.na(K_FIJO)) k_regla else K_FIJO
if (!is.na(K_FIJO)) regla <- "fijado a mano"
cl0 <- part[[as.character(kk)]]$kmedias

# Se numeran las tipologías de mayor a menor rendimiento medio del periodo (ln, solo observados)
orden <- order(-tapply(K$ln_rend_media, cl0, mean))
renum <- function(cl) match(cl, orden)
CL <- renum(cl0)
ward_k <- part[[as.character(kk)]]$ward

# ------------------------------------------------------------------ 5. sensibilidad
# Para comparar particiones con distinto número de casos se usa el ARI sobre los municipios comunes.
ari <- function(a, b) r3(adjustedRandIndex(a, b))
mcd <- covMcd(X, alpha = 0.75)
d2 <- mahalanobis(X, mcd$center, mcd$cov)
atip <- d2 > qchisq(0.975, ncol(X))
Xs <- scale(F[!atip, FAC])
cl_sin <- km(Xs, kk)
cl_pc <- km(scale(F[, PCS]), kk)
cl_sup <- km(cbind(X, sup = scale(log(K$ca22_cafe_sup_media_up_ha))), kk)
cl_resp <- km(cbind(X, scale(K[, c("ln_rend_media", "cv_rend", "tasa_mala_15")])), kk)
sens <- data.frame(
  alternativa = c("Ward con el mismo k", "sin atípicos multivariados (MCD)", "componentes en lugar de factores",
                  "factores + superficie media por unidad", "factores + respuestas"),
  n = c(n, sum(!atip), n, n, n),
  ari = c(ari(CL, ward_k), ari(CL[!atip], cl_sin), ari(CL, cl_pc), ari(CL, cl_sup), ari(CL, cl_resp)))
# k elegido sin atípicos con la misma regla (solo silueta, sin bootstrap, como referencia)
sil_sin <- sapply(KS, function(k) mean(silhouette(km(Xs, k), dist(Xs))[, "sil_width"]))

# ------------------------------------------------------------------ 6. perfiles
VAR_ORIG <- c("ca22_pct_asistencia_tecnica", "ca22_pct_obtuvo_credito", "ca22_pct_fertilizantes", "ca22_pct_abonos",
              "ca22_pct_podas", "ca22_cafe_sup_media_up_ha", "imm2020_im", "iter_pct_hli", "iter_graproes",
              "geo_alt_cafe_media_m", "tmax_media_anual", "ppt_fmam", "def_anual", "sd_tmax_media_anual",
              "frec_decl_ciclon")
RESP <- c("rend_periodo_t_ha", "ln_rend_media", "cv_rend", "tend_rend_t_ha_anio", "tasa_mala_15",
          "produccion_media_t", "cosechada_media_ha")
PF <- cbind(as.data.frame(X), K[, c(VAR_ORIG, RESP)])
perfil <- do.call(rbind, lapply(names(PF), function(v) {
  m <- tapply(PF[[v]], CL, mean); md <- tapply(PF[[v]], CL, median)
  data.frame(variable = v, tipo = ifelse(v %in% FAC, "factor (z)", ifelse(v %in% RESP, "respuesta", "original")),
             nombre = ifelse(v %in% FAC, NOM$nombre[match(v, NOM$columna)], ""),
             tipologia = as.integer(names(m)), media = m, mediana = md, media_global = mean(PF[[v]]),
             kruskal_p = kruskal.test(PF[[v]], factor(CL))$p.value)
}))
sil <- silhouette(CL, D)
T <- data.frame(cvegeo = F$cvegeo, municipio = F$municipio, nomddr = F$nomddr, tipologia = CL,
                silueta = sil[, "sil_width"], vecina = sil[, "neighbor"],
                tipologia_ward = NA, atipico_mcd = atip, d2_mcd = d2)
# Ward re-etiquetado a la tipología k-medias con la que más coincide
T$tipologia_ward <- apply(table(ward_k, CL), 1, which.max)[as.character(ward_k)]
T$nombre_tipologia <- if (length(NOMBRES_TIPO) == kk) NOMBRES_TIPO[CL] else paste("Tipología", CL)
write.csv(T, file.path(raiz, "data/processed/tipologias_municipio.csv"), row.names = FALSE, fileEncoding = "UTF-8")

wcsv <- function(x, f) write.csv(x, file.path(out, f), row.names = FALSE, fileEncoding = "UTF-8")
wcsv(IND, "clustering_indices.csv")
wcsv(JAC, "clustering_jaccard.csv")
wcsv(sens, "clustering_sensibilidad.csv")
wcsv(perfil, "clustering_perfiles.csv")

RES <- list(
  entrada = FAC, n = n, k_elegido = kk, regla = regla,
  nombres = if (length(NOMBRES_TIPO) == kk) as.list(NOMBRES_TIPO) else NULL,
  indices_kmedias = lapply(split(ik, ik$k), function(d) as.list(r3(unlist(d[, -2])))),
  k_validos = validos$k,
  tamanos = as.list(table(CL)),
  jaccard_elegido = r3(JAC$jaccard[JAC$k == kk & JAC$metodo == "kmedias"]),
  silueta_elegida = r3(mean(sil[, "sil_width"])),
  silueta_negativa = T$municipio[T$silueta < 0],
  sensibilidad = setNames(as.list(sens$ari), sens$alternativa),
  atipicos_mcd = T$municipio[atip],
  silueta_sin_atipicos_por_k = setNames(as.list(r3(sil_sin)), KS),
  municipios = lapply(split(T$municipio, T$tipologia), sort),
  ddr = lapply(split(T$nomddr, T$tipologia), function(x) as.list(sort(table(x), decreasing = TRUE))))
writeLines(toJSON(RES, auto_unbox = TRUE, pretty = TRUE, digits = NA, na = "null"),
           file.path(out, "clustering_resumen.json"), useBytes = TRUE)

# ------------------------------------------------------------------ figuras
png(file.path(out, "figuras", "fig_02_clustering_indices.png"), width = 2400, height = 800, res = 200)
par(mfrow = c(1, 3), mar = c(4.2, 4.2, 3, 1))
for (ind in c("silueta", "calinski_harabasz", "jaccard_min")) {
  a <- IND[IND$metodo == "kmedias", ]; w <- IND[IND$metodo == "ward", ]
  plot(a$k, a[[ind]], type = "b", pch = 19, col = "#1f4e79", ylim = range(a[[ind]], w[[ind]]),
       xlab = "Número de grupos (k)",
       ylab = c(silueta = "Silueta", calinski_harabasz = "Índice", jaccard_min = "Jaccard")[ind], main = c(silueta = "Silueta media", calinski_harabasz = "Calinski-Harabasz",
                                        jaccard_min = "Jaccard mínimo (bootstrap)")[ind])
  lines(w$k, w[[ind]], type = "b", pch = 1, lty = 2, col = "#c0504d")
  if (ind == "jaccard_min") abline(h = JACCARD_MIN, col = "grey50", lty = 3)
  abline(v = kk, col = "grey70")
  if (ind == "silueta") legend("topright", bty = "n", legend = c("k-medias", "Ward"), col = c("#1f4e79", "#c0504d"),
                               pch = c(19, 1), lty = c(1, 2))
}
invisible(dev.off())

png(file.path(out, "figuras", "fig_03_dendrograma_ward.png"), width = 2400, height = 1100, res = 200)
par(mar = c(1, 4.2, 3, 1))
plot(ward, labels = F$municipio, cex = 0.45, hang = -1, main = sprintf("Ward sobre los 8 factores (k = %d)", kk),
     xlab = "", sub = "", ylab = "Altura")
rect.hclust(ward, k = kk, border = "#c0504d")
invisible(dev.off())

png(file.path(out, "figuras", "fig_04_perfiles_tipologias.png"), width = 1800, height = 1100, res = 200)
M <- t(sapply(FAC, function(v) tapply(X[, v], CL, mean)))
par(mar = c(4.2, 17, 3, 5))
lim <- max(abs(M))
pal <- colorRampPalette(c("#b2182b", "#f7f7f7", "#2166ac"))(41)
image(seq_len(ncol(M)), seq_len(nrow(M)), t(M)[, nrow(M):1, drop = FALSE], col = pal, zlim = c(-lim, lim),
      axes = FALSE, xlab = "", ylab = "", main = "Media de cada factor (z)")
axis(1, at = seq_len(ncol(M)), labels = sprintf("%s\n(%d municipios)",
     if (ncol(M) == 3) c("Zona alta\ncentral", "Tierra baja\ntecnificada", "Sierra indígena\nde bajo manejo") else colnames(M),
     as.vector(table(CL))), padj = 0.7,
     cex.axis = 0.8)
axis(2, at = seq_len(nrow(M)), labels = rev(NOM$nombre[match(rownames(M), NOM$columna)]), las = 1, cex.axis = 0.8)
text(rep(seq_len(ncol(M)), each = nrow(M)), rep(nrow(M):1, ncol(M)), sprintf("%.2f", M), cex = 0.75)
invisible(dev.off())
cat("listo, k =", kk, "\n")
