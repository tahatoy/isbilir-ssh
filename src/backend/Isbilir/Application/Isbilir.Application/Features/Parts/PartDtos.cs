namespace Isbilir.Application.Features.Parts;

public record PartDto(
    string PartNo,
    string Name,
    decimal Price,
    int StockQty,
    bool InStock,
    IReadOnlyList<string> CompatibleModels);

public record PartSearch(string? ModelCode, string? Query, bool InStockOnly = false);
