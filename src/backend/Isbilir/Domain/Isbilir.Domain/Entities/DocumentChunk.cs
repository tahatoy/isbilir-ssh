namespace Isbilir.Domain.Entities;


public class DocumentChunk
{
    public int Id { get; set; }

    public int DocumentId { get; set; }
    public Document Document { get; set; } = null!;

    public int ChunkIndex { get; set; }               
    public string SectionPath { get; set; } = null!;   
    public string? ErrorCode { get; set; }            
    public string Content { get; set; } = null!;
    public int TokenCount { get; set; }
}
