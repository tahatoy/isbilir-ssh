using System.Text.Json.Serialization;
using Isbilir.API.Auth;
using Isbilir.API.Infrastructure;
using Isbilir.Application;
using Isbilir.Infrastructure;
using Scalar.AspNetCore;

// Repo kökündeki .env (GEMINI_API_KEY, AI_SERVICE_URL ...) ortam değişkeni olarak yüklenir.
DotEnv.Load();

var builder = WebApplication.CreateBuilder(args);

var connectionString = builder.Configuration.GetConnectionString("DefaultConnection")
    ?? throw new InvalidOperationException("ConnectionStrings:DefaultConnection tanımlı değil.");

builder.Services.AddApplication();
builder.Services.AddInfrastructure(connectionString, builder.Configuration);
builder.Services.AddKeycloakAuth(builder.Configuration, builder.Environment);
builder.Services.AddAiLimits(builder.Configuration);

builder.Services.AddControllers()
    .AddJsonOptions(o => o.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter()));
builder.Services.AddOpenApi();
builder.Services.AddProblemDetails();   // Hatalar standart RFC 9457 formatında döner
builder.Services.AddExceptionHandler<AppExceptionHandler>();

// Vue geliştirme sunucusu (Vite) farklı porttan çağırır.
const string WebCors = "web";
builder.Services.AddCors(o => o.AddPolicy(WebCors, p => p
    .WithOrigins(builder.Configuration["WEB_ORIGIN"] ?? "http://localhost:5173")
    .AllowAnyHeader()
    .AllowAnyMethod()));

var app = builder.Build();

app.UseExceptionHandler();
app.UseStatusCodePages();

if (app.Environment.IsDevelopment())
{
    app.MapOpenApi().AllowAnonymous();               // /openapi/v1.json
    app.MapScalarApiReference().AllowAnonymous();    // /scalar
}
else if (builder.Configuration["HTTPS_REDIRECT"] != "false")
{
    // Docker'da TLS'i önündeki ters vekil (Caddy/nginx) sonlandırıyorsa HTTPS_REDIRECT=false.
    app.UseHttpsRedirection();
}

app.UseCors(WebCors);
app.UseAuthentication();
app.UseAuthorization();
app.UseRateLimiter();

app.MapControllers();
app.MapGet("/health", () => Results.Ok(new { status = "ok" })).AllowAnonymous();

app.Run();
