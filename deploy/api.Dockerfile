# .NET API. Bağlam: repo kökü.  docker build -f deploy/api.Dockerfile -t isbilir-api .
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY src/backend/Isbilir/ src/backend/Isbilir/
RUN dotnet publish src/backend/Isbilir/Presentation/Isbilir.API/Isbilir.API.csproj -c Release -o /out /p:UseAppHost=false

FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /out .
ENV ASPNETCORE_URLS=http://+:8080 \
    ASPNETCORE_ENVIRONMENT=Production \
    HTTPS_REDIRECT=false
EXPOSE 8080
USER app
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD wget -qO- http://localhost:8080/health || exit 1
ENTRYPOINT ["dotnet", "Isbilir.API.dll"]
