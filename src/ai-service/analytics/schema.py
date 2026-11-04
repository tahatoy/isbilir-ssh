"""Text-to-SQL için izin verilen view'lar ve LLM'e verilen şema açıklaması.
Kişisel veri içermezler (müşteri adı, telefon, kullanıcı bilgisi yok)."""

ALLOWED_VIEWS = {"vw_servicerecords", "vw_servicerecordparts", "vw_warrantyclaims", "vw_tickets", "vw_machines"}

SCHEMA = """
vw_ServiceRecords   -- servis kayıtları (her satır bir servis ziyareti)
  ServiceRecordId int, TicketId int, ServiceDate datetime2, ClosedAt datetime2 NULL,
  SerialNo nvarchar, ModelCode nvarchar ('X-100','X-300','H-500','P-200'), ModelName nvarchar,
  ProductionBatch nvarchar (ör. 'P-2025-07'), SoldAt date,
  ErrorCode nvarchar NULL (ör. 'E-204'; teknisyen girdiği için yazım farkı olabilir: 'e204', 'E 204'),
  Symptom nvarchar, Diagnosis nvarchar NULL (kök neden, ör. 'Hidrolik pompa contası aşınmış'),
  ActionTaken nvarchar NULL, DurationMin int NULL, FirstTimeFix bit NULL (ilk seferde çözüldü mü),
  CustomerCity nvarchar, DealerName nvarchar, Region nvarchar (ör. 'Marmara','Ege')
vw_ServiceRecordParts  -- servis kayıtlarında değişen parçalar
  ServiceRecordId int, PartNo nvarchar (ör. 'HP-3001'), PartName nvarchar, Qty int, UnitPrice decimal
vw_WarrantyClaims   -- garanti talepleri
  ClaimId int, ServiceRecordId int, SerialNo nvarchar, ModelCode nvarchar, ProductionBatch nvarchar,
  CreatedAt datetime2, Decision nvarchar NULL ('Approved','Rejected'; NULL = karar bekliyor),
  AiSuggestion nvarchar NULL, DecidedAt datetime2 NULL, ErrorCode nvarchar NULL, Diagnosis nvarchar NULL, Region nvarchar
vw_Tickets          -- müşteri talepleri
  TicketId int, CreatedAt datetime2, Channel nvarchar ('Email','WebForm','Phone','Dealer'),
  Category nvarchar NULL ('Malfunction','Warranty','SparePart','Complaint','Other'),
  Priority nvarchar NULL ('Low','Normal','High','Urgent'), Status nvarchar, AssignedTeam nvarchar NULL,
  SerialNo nvarchar NULL, ModelCode nvarchar NULL, Region nvarchar
vw_Machines         -- satılmış makineler (bir partideki makine sayısı oran hesabı için)
  SerialNo nvarchar, ModelCode nvarchar, ModelName nvarchar, ProductionBatch nvarchar, SoldAt date,
  InstalledAt date NULL, WarrantyMonths int, CustomerCity nvarchar, DealerName nvarchar, Region nvarchar
"""
