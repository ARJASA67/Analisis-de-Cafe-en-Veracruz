# Instala los paquetes de R del proyecto en una biblioteca local del proyecto (.r_lib/, no se versiona),
# para que los scripts corran igual desde cualquier terminal. Se corre una sola vez:
#   Rscript scripts/03_supuestos/instalar_paquetes.R
options(timeout = 600)
lib <- file.path(normalizePath("."), ".r_lib")
dir.create(lib, showWarnings = FALSE)
p <- c("psych", "GPArotation", "FactoMineR", "MVN", "biotools", "fixest", "lmtest", "sandwich", "car",
       "robustbase", "fpc", "pROC", "ResourceSelection", "data.table", "jsonlite", "plm", "rrcov")
falta <- setdiff(p, rownames(installed.packages(lib.loc = c(lib, .libPaths()))))
if (length(falta)) install.packages(falta, lib = lib, repos = "https://cloud.r-project.org", type = "binary")
.libPaths(c(lib, .libPaths()))
ok <- sapply(p, requireNamespace, quietly = TRUE)
cat("Instalados:", sum(ok), "de", length(p), "\n")
if (!all(ok)) stop("Faltan: ", paste(p[!ok], collapse = ", "))
