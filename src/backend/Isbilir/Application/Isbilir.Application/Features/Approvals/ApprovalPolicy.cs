using Isbilir.Application.Common.Interfaces;
using Isbilir.Application.Common.Security;
using Isbilir.Domain.Enums;

namespace Isbilir.Application.Features.Approvals;

/// <summary>
/// Kim hangi işlemi talep edebilir, kim onaylayabilir? Kurallar kodda, tek yerde.
/// Dört göz ilkesi: talebi açan kişi kendi talebini onaylayamaz.
/// </summary>
public static class ApprovalPolicy
{
    private static readonly Dictionary<ApprovalType, string[]> Requesters = new()
    {
        [ApprovalType.PartOrder] = [AppRoles.FieldTechnician, AppRoles.DealerTechnician, AppRoles.SshManager, AppRoles.SystemAdmin],
        [ApprovalType.CustomerReply] = [AppRoles.CustomerRep, AppRoles.FieldTechnician, AppRoles.DealerTechnician,
            AppRoles.WarrantySpecialist, AppRoles.SshManager, AppRoles.SystemAdmin],
    };

    private static readonly Dictionary<ApprovalType, string[]> Deciders = new()
    {
        [ApprovalType.PartOrder] = [AppRoles.SshManager, AppRoles.SystemAdmin],
        [ApprovalType.CustomerReply] = [AppRoles.CustomerRep, AppRoles.SshManager, AppRoles.SystemAdmin],
    };

    public static bool CanRequest(ApprovalType type, ICurrentUser user) =>
        Requesters.TryGetValue(type, out var roles) && roles.Any(user.IsInRole);

    public static bool CanDecide(ApprovalType type, Guid requestedById, ICurrentUser user) =>
        user.UserId != requestedById
        && !user.IsDealerUser
        && Deciders.TryGetValue(type, out var roles) && roles.Any(user.IsInRole);

    public static IReadOnlyList<ApprovalType> DecidableTypes(ICurrentUser user) =>
        user.IsDealerUser ? [] : Deciders.Where(d => d.Value.Any(user.IsInRole)).Select(d => d.Key).ToList();
}
