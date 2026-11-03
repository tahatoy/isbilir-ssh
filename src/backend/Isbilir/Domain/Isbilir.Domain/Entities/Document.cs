namespace Isbilir.Domain.Entities;

public class Document
{
    public int Id { get; set; }
    public string SourcePath { get; set; } = null!;   
    public string Title { get; set; } = null!;
    public string DocType { get; set; } = null!;    
    public string? ModelCode { get; set; }           
    public string Version { get; set; } = null!;


    public string ContentHash { get; set; } = null!;
    public DateTime IngestedAt { get; set; }

    public ICollection<DocumentAllowedRole> AllowedRoles { get; set; } = new List<DocumentAllowedRole>();
    public ICollection<DocumentChunk> Chunks { get; set; } = new List<DocumentChunk>();
}
